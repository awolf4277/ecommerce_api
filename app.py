# app.py
import os
import sys
from pathlib import Path
from urllib.parse import quote_plus
from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from models import db
from schemas import ma

# --------------------------------------------------
# Paths & Environment Setup
# --------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent

# Ensure BASE_DIR is on sys.path for imports like 'routes.api_routes'
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# --------------------------------------------------
# Blueprint Import (handles both layouts)
# --------------------------------------------------
try:
    # Preferred: X:\Ecommerce_api\routes\api_routes.py
    from routes.api_routes import api as api_bp
except ModuleNotFoundError:
    try:
        # Fallback: X:\Ecommerce_api\api_routes.py
        from api_routes import api as api_bp
    except ModuleNotFoundError:
        # Final fallback: X:\Ecommerce_api\routes\api.py
        from routes.api import api as api_bp

# --------------------------------------------------
# Flask App Configuration
# --------------------------------------------------
UPLOADS_DIR = BASE_DIR / "static" / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(
    __name__,
    static_folder=str(BASE_DIR / "static"),
    static_url_path="/static",
)

# Allow routes with or without trailing slash
app.url_map.strict_slashes = False

# ✅ Fix: prevent favicon 404 spam
@app.get("/favicon.ico")
def favicon():
    return ("", 204)

# --------------------------------------------------
# Database Config
# --------------------------------------------------
DB_USER = os.getenv("DB_USER", "ecom_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "changeme")
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "ecommerce_api")
DB_DRIVER = os.getenv("DB_DRIVER", "mysql+mysqlconnector")

safe_pw = quote_plus(DB_PASSWORD or "")
SQLALCHEMY_DATABASE_URI = f"{DB_DRIVER}://{DB_USER}:{safe_pw}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

app.config.update(
    SQLALCHEMY_DATABASE_URI=SQLALCHEMY_DATABASE_URI,
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    JSON_SORT_KEYS=False,
    UPLOAD_FOLDER=str(UPLOADS_DIR),
    ALLOWED_IMAGE_EXTENSIONS={"png", "jpg", "jpeg", "gif", "webp"},
)

# --------------------------------------------------
# CORS Configuration (Frontend Dev Server)
# --------------------------------------------------
CORS(app, resources={r"/api/*": {"origins": ["http://127.0.0.1:5173", "http://localhost:5173"]}})

# --------------------------------------------------
# Initialize Extensions
# --------------------------------------------------
db.init_app(app)
ma.init_app(app)

# --------------------------------------------------
# Health & Root Routes
# --------------------------------------------------
@app.get("/health")
@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/")
def root():
    return {
        "service": "ecommerce_api",
        "ok": True,
        "try": ["/health", "/api/users", "/api/products", "/api/orders"]
    }, 200

# --------------------------------------------------
# Register Blueprint
# --------------------------------------------------
app.register_blueprint(api_bp, url_prefix="/api")

# --------------------------------------------------
# Bootstrap
# --------------------------------------------------
if __name__ == "__main__":
    print(">> starting app with DB:", SQLALCHEMY_DATABASE_URI)
    with app.app_context():
        db.create_all()
        print(">> tables created/verified; uploads dir:", UPLOADS_DIR)
    app.run(host="127.0.0.1", port=5000, debug=True)











