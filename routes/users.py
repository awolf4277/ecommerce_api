# app/blueprints/users.py
from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash
from jose import jwt
from datetime import timedelta, datetime, timezone
from app import db  # or from . import db if structured differently
from app.models import User  # adjust model import to your project
from flask import current_app as app

users_bp = Blueprint("users", __name__, url_prefix="/api/users")

def encode_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=8)).timestamp()),
    }
    return jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")

@users_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "email and password required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "invalid credentials"}), 401

    token = encode_token(user.id)
    return jsonify({"access_token": token})




