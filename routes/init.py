from flask import Blueprint

api = Blueprint("api", __name__)

from .users import bp as users_bp
from .products import bp as products_bp
try:
    from .orders import bp as orders_bp
except Exception:
    orders_bp = None

api.register_blueprint(users_bp, url_prefix="/users")
api.register_blueprint(products_bp, url_prefix="/products")
if orders_bp:
    api.register_blueprint(orders_bp, url_prefix="/orders")


