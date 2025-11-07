from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash
from ..extensions import db, limiter
from ..models import Customer
from ..schemas import login_schema, customers_public_schema
from ..auth import encode_token

customers_bp = Blueprint("customers", __name__, url_prefix="/customers")

@customers_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True) or {}
    errors = login_schema.validate(data)
    if errors:
        return jsonify({"errors": errors}), 400
    cust = Customer.query.filter_by(email=data.get("email")).first()
    if not cust or not check_password_hash(cust.password_hash, data.get("password") or ""):
        return jsonify({"error": "invalid credentials"}), 401
    return jsonify({"access_token": encode_token(cust.id)}), 200

@customers_bp.get("")
def list_customers():
    page = int(request.args.get("page", 1))
    per_page = min(int(request.args.get("per_page", 10)), 100)
    pagination = Customer.query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "items": customers_public_schema.dump(pagination.items),
        "page": page, "per_page": per_page, "total": pagination.total
    })
