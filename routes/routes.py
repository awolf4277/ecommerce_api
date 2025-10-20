
import os
from uuid import uuid4
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from models import db, User, Product, Order, order_product
from schemas import ProductSchema, UserSchema, OrderSchema
from config import ALLOWED_IMAGE_EXTENSIONS

api = Blueprint("api", __name__)

product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
user_schema = UserSchema()
users_schema = UserSchema(many=True)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)

# ------- helpers -------
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

def ensure_upload_dir():
    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir

# ------- Products -------
@api.get("/products")
def list_products():
    items = Product.query.order_by(Product.id.asc()).all()
    return jsonify(products_schema.dump(items))

@api.post("/products")
def create_product():
    data = request.get_json() or {}
    errors = product_schema.validate(data)
    if errors:
        return {"errors": errors}, 400
    p = Product(
        name=data["name"],
        price=data["price"],
        stock=data.get("stock", 0),
        image_url=data.get("image_url"),
        image_alt=data.get("image_alt"),
    )
    db.session.add(p)
    db.session.commit()
    return product_schema.jsonify(p), 201

@api.get("/products/<int:pid>")
def get_product(pid):
    p = Product.query.get_or_404(pid)
    return product_schema.jsonify(p)

@api.patch("/products/<int:pid>")
def update_product(pid):
    p = Product.query.get_or_404(pid)
    data = request.get_json() or {}
    errors = product_schema.validate(data, partial=True)
    if errors:
        return {"errors": errors}, 400
    for k in ["name", "price", "stock", "image_url", "image_alt"]:
        if k in data:
            setattr(p, k, data[k])
    db.session.commit()
    return product_schema.jsonify(p)

@api.delete("/products/<int:pid>")
def delete_product(pid):
    p = Product.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    return "", 204

# ------- Image upload for a product -------
@api.post("/products/<int:pid>/image")
def upload_product_image(pid):
    p = Product.query.get_or_404(pid)

    if "file" not in request.files:
        return {"error": "No file part: use multipart/form-data with file=<image>"}, 400
    file = request.files["file"]
    if file.filename == "":
        return {"error": "No selected file"}, 400
    if not allowed_file(file.filename):
        return {"error": f"Invalid extension. Allowed: {sorted(ALLOWED_IMAGE_EXTENSIONS)}"}, 400

    upload_dir = ensure_upload_dir()
    # unique, safe filename
    ext = file.filename.rsplit(".", 1)[1].lower()
    fname = f"{uuid4().hex}_{secure_filename(file.filename.rsplit('.', 1)[0])}.{ext}"
    path = os.path.join(upload_dir, fname)
    file.save(path)

    # public URL for the saved file (served by Flask static)
    rel_url = f"/static/uploads/{fname}"
    p.image_url = rel_url
    if not p.image_alt:
        p.image_alt = p.name
    db.session.commit()

    return {
        "message": "Image uploaded",
        "image_url": rel_url,
        "product": product_schema.dump(p),
    }, 201

# ------- Users (minimal) -------
@api.get("/users")
def list_users():
    items = User.query.order_by(User.id.asc()).all()
    return jsonify(users_schema.dump(items))

# ------- Orders (minimal create from items) -------
@api.post("/orders")
def create_order():
    data = request.get_json() or {}
    errors = order_schema.validate(data)
    if errors:
        return {"errors": errors}, 400

    user_id = data["user_id"]
    items = data.get("items", [])

    o = Order(user_id=user_id)
    db.session.add(o)
    db.session.flush()

    for item in items:
        pid = item["product_id"]
        qty = int(item.get("quantity", 1))
        db.session.execute(order_product.insert().values(
            order_id=o.id, product_id=pid, quantity=qty
        ))

    db.session.commit()
    o = Order.query.get(o.id)  # reload with relationships
    return order_schema.jsonify(o), 201
