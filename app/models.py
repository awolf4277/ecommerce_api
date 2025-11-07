from .extensions import db

# --- Association tables ---
service_mechanic = db.Table(
    "service_mechanic",
    db.Column("service_ticket_id", db.Integer, db.ForeignKey("service_ticket.id"), primary_key=True),
    db.Column("mechanic_id", db.Integer, db.ForeignKey("mechanic.id"), primary_key=True),
)

ticket_parts = db.Table(
    "ticket_parts",
    db.Column("service_ticket_id", db.Integer, db.ForeignKey("service_ticket.id"), primary_key=True),
    db.Column("inventory_id", db.Integer, db.ForeignKey("inventory.id"), primary_key=True),
    # Optional challenge: quantity column
    # db.Column("quantity", db.Integer, nullable=False, default=1),
)

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Mechanic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    tickets = db.relationship("ServiceTicket", secondary=service_mechanic, back_populates="mechanics")

class ServiceTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(500))
    customer_id = db.Column(db.Integer, db.ForeignKey("customer.id"), nullable=False)
    customer = db.relationship("Customer", backref="tickets")
    mechanics = db.relationship("Mechanic", secondary=service_mechanic, back_populates="tickets")
    parts = db.relationship("Inventory", secondary=ticket_parts, back_populates="tickets")

class Inventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    price = db.Column(db.Float, nullable=False)
    tickets = db.relationship("ServiceTicket", secondary=ticket_parts, back_populates="parts")
