from werkzeug.security import generate_password_hash
from app import create_app
from app.models import db, Customer, Mechanic, ServiceTicket, Inventory

app = create_app()
with app.app_context():
    db.drop_all(); db.create_all()
    c = Customer(email="demo@shop.com", password_hash=generate_password_hash("demo"))
    m1 = Mechanic(name="Alex"); m2 = Mechanic(name="Riley")
    t1 = ServiceTicket(customer=c, description="Oil change")
    p1 = Inventory(name="Brake Pad", price=39.99)
    db.session.add_all([c, m1, m2, t1, p1])
    db.session.commit()
print("Seeded: demo@shop.com / demo")
