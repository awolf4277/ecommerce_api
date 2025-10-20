from flask import Blueprint, request, jsonify
from models import db, Order, Product, order_product
from schemas import OrderSchema


bp = Blueprint("orders", __name__)
order_schema = OrderSchema()
orders_schema = OrderSchema(many=True)


@bp.get("/")
def list_orders():
return orders_schema.jsonify(Order.query.order_by(Order.id).all())


@bp.post("/")
def create_order():
data = request.get_json(force=True)
payload = order_schema.load(data)


order = Order(user_id=payload["user_id"])
db.session.add(order)
db.session.flush() # get order.id


# attach items
for item in payload.get("items", []):
product = Product.query.get_or_404(item["product_id"])
qty = int(item.get("quantity", 1))
db.session.execute(
order_product.insert().values(order_id=order.id, product_id=product.id, quantity=qty)
)


db.session.commit()
return order_schema.jsonify(order), 201


