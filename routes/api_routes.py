# routes/api_routes.py
import os
from uuid import uuid4
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app, url_for
from werkzeug.utils import secure_filename

from models import db, User, Product, Order, OrderProduct
from schemas import UserSchema, ProductSchema, OrderSchema

api = Blueprint("api", __name__)

# -------------------- Schemas --------------------
user_schema = UserSchema()
users_schema = UserSchema(many=True)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)

# -------------------- Helpers --------------------
def _allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    allowed = current_app.config.get(
        "ALLOWED_IMAGE_EXTENSIONS", {"png", "jpg", "jpeg", "gif", "webp"}
    )
    return ext in allowed

def _ensure_upload_dir() -> str:
    upload_dir = current_app.config.get("UPLOAD_FOLDER") or os.path.join(
        current_app.root_path, "static", "uploads"
    )
    current_app.config["UPLOAD_FOLDER"] = upload_dir
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir

def _json():
    return request.get_json(silent=True) or {}

# -------------------- Health --------------------
@api.get("/health")
def api_health():
    return {"status": "ok"}, 200

# ===================== USERS =====================
@api.get("/users")
def list_users():
    items = User.query.order_by(User.id.asc()).all()
    return jsonify(users_schema.dump(items)), 200

@api.post("/users")
def create_user():
    data = _json()
    errs = user_schema.validate(data)
    if errs:
        return {"errors": errs}, 400
    u = User(
        name=data.get("name"),
        address=data.get("address"),
        email=data.get("email"),
    )
    db.session.add(u)
    db.session.commit()
    return user_schema.jsonify(u), 201

@api.get("/users/<int:user_id>")
def get_user(user_id: int):
    u = User.query.get_or_404(user_id)
    return user_schema.jsonify(u)

@api.put("/users/<int:user_id>")
def update_user(user_id: int):
    u = User.query.get_or_404(user_id)
    data = _json()
    u.name = data.get("name", u.name)
    u.address = data.get("address", u.address)
    u.email = data.get("email", u.email)
    db.session.commit()
    return user_schema.jsonify(u)

@api.delete("/users/<int:user_id>")
def delete_user(user_id: int):
    u = User.query.get_or_404(user_id)
    db.session.delete(u)
    db.session.commit()
    return {"message": "deleted"}, 200

# ===================== PRODUCTS =====================
@api.get("/products")
def list_products():
    items = Product.query.order_by(Product.id.asc()).all()
    return jsonify(products_schema.dump(items)), 200

@api.post("/products")
def create_product():
    """
    Accepts either:
      {
        "product_name": "Keyboard", "price": 49.99, "description": "...", "image_filename": "keyboard.jpg"
      }
    or legacy alias:
      { "name": "Keyboard", "price": 49.99, ... }
    """
    data = _json()
    # --- alias support: map "name" -> "product_name" if needed
    pname = data.get("product_name") or data.get("name")
    if not pname:
        return {"error": "product_name (or name) is required"}, 400

    # Validate through schema (ensure product_name present)
    to_validate = {**data, "product_name": pname}
    errs = product_schema.validate(to_validate)
    if errs:
        return {"errors": errs}, 400

    p = Product(
        product_name=pname,
        price=data.get("price"),
        description=data.get("description"),
        image_filename=data.get("image_filename"),
    )
    db.session.add(p)
    db.session.commit()
    return product_schema.jsonify(p), 201

@api.get("/products/<int:product_id>")
def get_product(product_id: int):
    p = Product.query.get_or_404(product_id)
    return product_schema.jsonify(p)

@api.put("/products/<int:product_id>")
def update_product(product_id: int):
    """
    Accepts either "product_name" or legacy "name" to update the title.
    """
    p = Product.query.get_or_404(product_id)
    data = _json()

    # normalize alias for name
    if "name" in data and "product_name" not in data:
        data["product_name"] = data["name"]

    p.product_name = data.get("product_name", p.product_name)
    p.price = data.get("price", p.price)
    p.description = data.get("description", p.description)
    p.image_filename = data.get("image_filename", p.image_filename)

    db.session.commit()
    return product_schema.jsonify(p)

@api.delete("/products/<int:product_id>")
def delete_product(product_id: int):
    p = Product.query.get_or_404(product_id)
    db.session.delete(p)
    db.session.commit()
    return {"message": "deleted"}, 200

# Optional: upload/attach image file; stores only filename, schema computes URL if needed
@api.post("/products/<int:pid>/image")
def upload_product_image(pid: int):
    product = Product.query.get_or_404(pid)
    if "file" not in request.files:
        return {"error": "No file provided"}, 400
    f = request.files["file"]
    if not f.filename:
        return {"error": "Empty filename"}, 400
    if not _allowed_file(f.filename):
        return {"error": "Invalid file extension"}, 400

    upload_dir = _ensure_upload_dir()
    unique_name = f"{uuid4().hex}_{secure_filename(f.filename)}"
    dst = os.path.join(upload_dir, unique_name)
    f.save(dst)

    product.image_filename = unique_name
    db.session.commit()

    return {
        "message": "Image uploaded",
        "image_filename": unique_name,
        "image_url": url_for("static", filename=f"uploads/{unique_name}"),
    }, 201

# ===================== ORDERS =====================
@api.get("/orders")
def list_orders():
    items = Order.query.order_by(Order.id.asc()).all()
    return jsonify(orders_schema.dump(items)), 200

@api.post("/orders")
def create_order():
    """
    Body: { "user_id": 1, "order_date": "2025-10-17T12:34:56" }
    - order_date must be ISO-8601 parsable by datetime.fromisoformat
    """
    data = _json()
    user_id = data.get("user_id")
    order_date = data.get("order_date")

    if not user_id or not order_date:
        return {"error": "user_id and order_date are required"}, 400

    try:
        parsed_dt = datetime.fromisoformat(order_date)
    except Exception:
        return {
            "error": "order_date must be ISO format, e.g. 2025-10-17T12:34:56"
        }, 400

    o = Order(user_id=user_id, order_date=parsed_dt)
    db.session.add(o)
    db.session.commit()
    return order_schema.jsonify(o), 201

@api.put("/orders/<int:order_id>/add_product/<int:product_id>")
def add_product_to_order(order_id: int, product_id: int):
    o = Order.query.get_or_404(order_id)
    Product.query.get_or_404(product_id)  # ensure exists

    # prevent duplicate pair (also enforced by UniqueConstraint)
    existing = OrderProduct.query.filter_by(order_id=o.id, product_id=product_id).first()
    if existing:
        return {"error": "product already in order"}, 400

    qty = int(_json().get("quantity", 1))
    db.session.add(OrderProduct(order_id=o.id, product_id=product_id, quantity=max(1, qty)))
    db.session.commit()
    return {"message": "added"}, 200

@api.delete("/orders/<int:order_id>/remove_product/<int:product_id>")
def remove_product_from_order(order_id: int, product_id: int):
    link = OrderProduct.query.filter_by(order_id=order_id, product_id=product_id).first()
    if not link:
        return {"error": "product not in order"}, 404
    db.session.delete(link)
    db.session.commit()
    return {"message": "removed"}, 200

@api.get("/orders/user/<int:user_id>")
def get_orders_for_user(user_id: int):
    items = Order.query.filter_by(user_id=user_id).order_by(Order.id.asc()).all()
    return jsonify(orders_schema.dump(items)), 200

@api.get("/orders/<int:order_id>/products")
def get_products_for_order(order_id: int):
    o = Order.query.get_or_404(order_id)
    return jsonify(products_schema.dump(o.products)), 200




