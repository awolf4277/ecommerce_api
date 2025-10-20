# seed.py
from app import app, db
from models import Product, User, Order, OrderProduct

sample_products = [
    {"name": "Mechanical Keyboard", "price": 79.99, "description": "RGB, hot-swappable", "image_filename": "keyboard.png"},
    {"name": "Wireless Mouse", "price": 29.99, "description": "Silent clicks, 2.4GHz", "image_filename": "mouse.png"},
    {"name": "USB-C Hub", "price": 39.99, "description": "HDMI + PD + USB 3.0", "image_filename": "hub.png"},
]

sample_users = [
    {"email": "alice@example.com"},
    {"email": "bob@example.com"},
]

if __name__ == "__main__":
    with app.app_context():
        # Drop and recreate tables
        db.drop_all()
        db.create_all()

        # Insert sample users and products
        products = [Product(**p) for p in sample_products]
        users = [User(**u) for u in sample_users]
        db.session.add_all(products + users)
        db.session.commit()

        # Add a sample order (Alice buys 2x keyboard, 1x mouse)
        order = Order(user_id=users[0].id)
        db.session.add(order)
        db.session.flush()  # ensures order.id exists

        db.session.add_all([
            OrderProduct(order_id=order.id, product_id=products[0].id, quantity=2),
            OrderProduct(order_id=order.id, product_id=products[1].id, quantity=1),
        ])
        db.session.commit()

        print("Seed complete.")


