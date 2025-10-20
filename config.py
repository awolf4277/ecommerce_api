# config.py
import os
from pathlib import Path
from urllib.parse import quote_plus

# Load .env that lives next to this file (handles UTF-8 BOM and overrides)
BASE_DIR = Path(__file__).resolve().parent
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env", override=True, encoding="utf-8-sig")
except Exception:
    pass  # proceed if python-dotenv isn't available

# ----- Database settings -----
DB_DRIVER = os.getenv("DB_DRIVER", "mysql+mysqlconnector")
DB_USER = os.getenv("DB_USER", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")  # <-- use the ENV KEY, not your actual password string
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "ecommerce_api")

# URL-encode the password to handle special characters like @ : / # ? &
ENC_PWD = quote_plus(DB_PASSWORD)

SQLALCHEMY_DATABASE_URI = f"{DB_DRIVER}://{DB_USER}:{ENC_PWD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
SQLALCHEMY_ECHO = bool(int(os.getenv("SQLALCHEMY_ECHO", "0")))
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")

# ----- Image / upload settings -----
UPLOAD_FOLDER = str(BASE_DIR / "static" / "uploads")
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

