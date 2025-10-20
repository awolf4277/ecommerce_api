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

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS

def ensure_upload_dir():
    upload_dir = current_app.config.get("UPLOAD_FOLDER")
    if not upload_dir:
        upload_dir = os.path.join(current_app.root_path, "static", "uploads")
        current_app.config["UPLOAD_FOLDER"] = upload_dir
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir

@api.get("/health")
def api_health():
    return {"status": "ok"}, 200

@api.get("/products")
def list_products():
    products = Product.query.all()
    return jsonify(products_schema.dump(products))

@api.post("/products")
def create_product():
    data = request.get_json()
    errors = product_schema.validate(data)
    if errors:
        return {"errors": errors}, 400
    product = Product(**data)
    db.session.add(product)
    db.session.commit()
    return product_schema.jsonify(product), 201

@api.get("/users")
def list_users():
    users = User.query.all()
    return jsonify(users_schema.dump(users))

@api.post("/users")
def create_user():
    data = request.get_json()
    errors = user_schema.validate(data)
    if errors:
        return {"errors": errors}, 400
    user = User(**data)
    db.session.add(user)
    db.session.commit()
    return user_schema.jsonify(user), 201

@api.get("/orders")
def list_orders():
    orders = Order.query.all()
    return jsonify(orders_schema.dump(orders))

@api.post("/orders")
def create_order():
    data = request.get_json()
    user_id = data.get("user_id")
    items = data.get("items", [])
    if not user_id or not items:
        return {"error": "user_id and items required"}, 400

    order = Order(user_id=user_id)
    db.session.add(order)
    db.session.flush()

    for item in items:
        pid = item.get("product_id")
        qty = int(item.get("quantity", 1))
        db.session.execute(
            order_product.insert().values(order_id=order.id, product_id=pid, quantity=qty)
        )

    db.session.commit()
    order = Order.query.get(order.id)
    return order_schema.jsonify(order), 201

@api.post("/products/<int:pid>/image")
def upload_product_image(pid):
    product = Product.query.get_or_404(pid)
    if "file" not in request.files:
        return {"error": "No file provided"}, 400
    file = request.files["file"]
    if not allowed_file(file.filename):
        return {"error": "Invalid file extension"}, 400

    upload_dir = ensure_upload_dir()
    filename = f"{uuid4().hex}_{secure_filename(file.filename)}"
    path = os.path.join(upload_dir, filename)
    file.save(path)

    product.image_url = f"/static/uploads/{filename}"
    db.session.commit()

    return {"message": "Image uploaded", "image_url": product.image_url}, 201
