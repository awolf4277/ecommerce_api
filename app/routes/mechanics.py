from flask import Blueprint, jsonify
from sqlalchemy import func
from ..extensions import db
from ..models import Mechanic, service_mechanic

mechanics_bp = Blueprint("mechanics", __name__, url_prefix="/mechanics")

@mechanics_bp.get("/top")
def top_mechanics():
    q = (
        db.session.query(
            Mechanic.id,
            Mechanic.name,
            func.count(service_mechanic.c.service_ticket_id).label("tickets")
        )
        .join(service_mechanic, Mechanic.id == service_mechanic.c.mechanic_id)
        .group_by(Mechanic.id)
        .order_by(func.count(service_mechanic.c.service_ticket_id).desc())
        .limit(10)
    )
    return jsonify([{"id": i, "name": n, "tickets": t} for i, n, t in q.all()])
