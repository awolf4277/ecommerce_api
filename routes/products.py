from flask import Blueprint, request, current_app
from werkzeug.utils import secure_filename
from pathlib import Path
from models import db, Product
from schemas import ProductSchema

bp = Blueprint("products", __name__)
product_schema = ProductSchema()
products_schema = ProductSchema(many=True)

def _allowed_ext(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config.get("ALLOWED_IMAGE_EXTENSIONS", {"png","jpg","jpeg","gif","webp"})

@bp.get("/")
def list_products():
    return products_schema.jsonify(Product.query.order_by(Product.id).all())

@bp.post("/")
def create_product():
    data = request.get_json(force=True)
    payload = product_schema.load(data)
    obj = Product(**payload)
    db.session.add(obj)
    db.session.commit()
    return product_schema.jsonify(obj), 201

# NEW: upload product image (multipart/form-data)
@bp.post("/<int:pid>/image")
def upload_image(pid):
    product = Product.query.get_or_404(pid)

    if "file" not in request.files:
        return {"error": "no file part"}, 400

    file = request.files["file"]
    if file.filename == "":
        return {"error": "no selected file"}, 400

    if not _allowed_ext(file.filename):
        return {"error": "unsupported file type"}, 400

    filename = secure_filename(file.filename)
    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)
    save_path = upload_dir / filename
    file.save(save_path)

    # Store URL for the static file (served by Flask)
    product.image_url = f"/static/uploads/{filename}"
    if not product.image_alt:
        product.image_alt = product.name
    db.session.commit()

    return product_schema.jsonify(product), 201





