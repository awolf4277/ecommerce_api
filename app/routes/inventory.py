from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import Inventory
from ..schemas import inventory_schema, inventories_schema
from ..auth import token_required

inventory_bp = Blueprint("inventory", __name__, url_prefix="/inventory")

@inventory_bp.get("")
@token_required
def list_items(customer_id):
    items = Inventory.query.all()
    return jsonify(inventories_schema.dump(items))

@inventory_bp.post("")
@token_required
def create_item(customer_id):
    data = request.get_json(silent=True) or {}
    if not data.get("name") or data.get("price") is None:
        return jsonify({"error": "name and price required"}), 400
    item = Inventory(name=data["name"], price=float(data["price"]))
    db.session.add(item); db.session.commit()
    return jsonify(inventory_schema.dump(item)), 201

@inventory_bp.put("/<int:item_id>")
@token_required
def update_item(customer_id, item_id):
    item = Inventory.query.get_or_404(item_id)
    data = request.get_json(silent=True) or {}
    if "name" in data: item.name = data["name"]
    if "price" in data: item.price = float(data["price"])
    db.session.commit()
    return jsonify(inventory_schema.dump(item))

@inventory_bp.delete("/<int:item_id>")
@token_required
def delete_item(customer_id, item_id):
    item = Inventory.query.get_or_404(item_id)
    db.session.delete(item); db.session.commit()
    return "", 204
