# seed.py
from app import app
from models import db, User, Product, Order, order_product

with app.app_context():
    # start clean
    db.drop_all()
    db.create_all()

    # base data
    users = [
        User(name="Alice", email="alice@example.com"),
        User(name="Bob", email="bob@example.com"),
    ]
    products = [
        Product(name="Keyboard", price=49.99, stock=20, image_url="/static/img/keyboard.png", image_alt="Keyboard")
        Product(name="Mouse", price=24.99, stock=50),
        Product(name="Monitor", price=199.99, stock=10),
    ]

    db.session.add_all(users + products)
    db.session.flush()  # get ids

    # example order for Alice: 2x Keyboard, 1x Monitor
    order1 = Order(user_id=users[0].id)
    db.session.add(order1)
    db.session.flush()

    db.session.execute(order_product.insert().values(
        order_id=order1.id, product_id=products[0].id, quantity=2
    ))
    db.session.execute(order_product.insert().values(
        order_id=order1.id, product_id=products[2].id, quantity=1
    ))

    db.session.commit()
    print("Seed complete.")



