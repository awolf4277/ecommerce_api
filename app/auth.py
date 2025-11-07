from functools import wraps
from datetime import datetime, timedelta, timezone
from flask import request, jsonify, current_app
from jose import jwt, JWTError

# 🔐 Create token for a customer
def encode_token(customer_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(customer_id),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=8)).timestamp()),  # token expires in 8h
        "role": "customer",
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")

# 🔍 Decode token and return customer_id if valid
def decode_token(token: str):
    try:
        payload = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
        return int(payload.get("sub"))
    except JWTError:
        return None

# 🧩 Decorator: verify Bearer token
def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": "missing bearer token"}), 401

        token = auth.split(" ", 1)[1]
        customer_id = decode_token(token)
        if not customer_id:
            return jsonify({"error": "invalid or expired token"}), 401

        # Pass customer_id into the route function
        return fn(customer_id=customer_id, *args, **kwargs)

    return wrapper
