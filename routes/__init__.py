from flask import Flask, jsonify
from flask_cors import CORS
import os
from .extensions import db, ma, cache, limiter


def create_app():
    app = Flask(__name__)

    # === Configuration ===
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///dev.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")
    app.config["CACHE_TYPE"] = os.getenv("CACHE_TYPE", "SimpleCache")
    app.config["CACHE_DEFAULT_TIMEOUT"] = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "60"))

    # === Initialize Extensions ===
    db.init_app(app)
    ma.init_app(app)
    cache.init_app(app)
    limiter.init_app(app)
    CORS(app, resources={r"/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}})

    # === Health Check ===
    @app.get("/health")
    def health():
        return jsonify({"ok": True, "service": "mechanic_shop_api_advanced"}), 200

    # === Blueprints ===
    from .routes.customers import customers_bp
    from .routes.service_tickets import tickets_bp
    from .routes.mechanics import mechanics_bp
    from .routes.inventory import inventory_bp

    app.register_blueprint(customers_bp)
    app.register_blueprint(tickets_bp)
    app.register_blueprint(mechanics_bp)
    app.register_blueprint(inventory_bp)

    # === Database Setup ===
    with app.app_context():
        db.create_all()

    return app
