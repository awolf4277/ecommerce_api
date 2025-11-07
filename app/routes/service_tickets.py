from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models import ServiceTicket, Mechanic, Inventory
from ..auth import token_required

tickets_bp = Blueprint("service_tickets", __name__, url_prefix="/service_tickets")

@tickets_bp.get("/my-tickets")
@token_required
def my_tickets(customer_id):
    rows = ServiceTicket.query.filter_by(customer_id=customer_id).all()
    return jsonify([{"id": t.id, "description": t.description} for t in rows])

@tickets_bp.put("/<int:ticket_id>/edit")
def edit_ticket_mechanics(ticket_id):
    data = request.get_json(silent=True) or {}
    add_ids = data.get("add_ids", [])
    remove_ids = data.get("remove_ids", [])
    t = ServiceTicket.query.get_or_404(ticket_id)
    if add_ids:
        mechs = Mechanic.query.filter(Mechanic.id.in_(add_ids)).all()
        for m in mechs:
            if m not in t.mechanics:
                t.mechanics.append(m)
    if remove_ids:
        t.mechanics = [m for m in t.mechanics if m.id not in remove_ids]
    db.session.commit()
    return jsonify({"id": t.id, "mechanic_ids": [m.id for m in t.mechanics]})

@tickets_bp.post("/<int:ticket_id>/add-part/<int:inventory_id>")
def add_part_to_ticket(ticket_id, inventory_id):
    t = ServiceTicket.query.get_or_404(ticket_id)
    part = Inventory.query.get_or_404(inventory_id)
    if part not in t.parts:
        t.parts.append(part)
        db.session.commit()
    return jsonify({"id": t.id, "parts": [{"id": p.id, "name": p.name} for p in t.parts]})
