from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
from jose import jwt
from datetime import datetime, timedelta, timezone
import os

# Extensions
db = SQLAlchemy()
cache = Cache()
limiter = Limiter(key_func=get_remote_address, default_limits=["50 per hour"])

def create_app():
    app = Flask(__name__)

    # ==============================
    # 🔧 CONFIGURATION
    # ==============================
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///dev.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")
    app.config["CACHE_TYPE"] = os.getenv("CACHE_TYPE", "SimpleCache")
    app.config["CACHE_DEFAULT_TIMEOUT"] = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "60"))

    # Initialize extensions
    db.init_app(app)
    cache.init_app(app)
    limiter.init_app(app)

    # ==============================
    # 🩺 HEALTH CHECK
    # ==============================
    @app.get("/health")
    def health():
        return (
            jsonify(
                {
                    "ok": True,
                    "service": "ecommerce_api",
                    "message": "running",
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    # ==============================
    # 🔐 SIMPLE DEMO LOGIN (JWT)
    # ==============================
    @app.post("/api/users/login")
    @limiter.limit("5 per minute")
    def login():
        """Mock login that issues JWT for any valid email/password.
        In a real app, you’d validate user credentials from the DB.
        """
        data = request.get_json(silent=True) or {}
        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return jsonify({"error": "email and password required"}), 400

        # For demo: you can later replace with a real User model check
        now = datetime.now(timezone.utc)
        payload = {
            "sub": email,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(hours=8)).timestamp()),
        }
        token = jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")
        return jsonify({"access_token": token}), 200

    # ==============================
    # 🧠 CACHED EXAMPLE ROUTE
    # ==============================
    @app.get("/api/mechanics/top")
    @cache.cached(timeout=30)
    def top_mechanics():
        """Example cached route"""
        data = {"top": [{"name": "Alex"}, {"name": "Riley"}], "cached": True}
        return jsonify(data), 200

    # ==============================
    # 🔗 REGISTER BLUEPRINTS
    # ==============================
    from .blueprints.users import users_bp   # your new login route file
    from .blueprints.products import products_bp  # example existing
    from .blueprints.orders import orders_bp      # example existing

    app.register_blueprint(users_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(orders_bp)

    # ==============================
    # 🧱 DB INIT
    # ==============================
    with app.app_context():
        db.create_all()

    return app


