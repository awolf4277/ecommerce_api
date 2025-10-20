# schemas.py
from flask import url_for
from flask_marshmallow import Marshmallow
from marshmallow import fields, EXCLUDE

ma = Marshmallow()

# -----------------------------
# Product
# -----------------------------
class ProductSchema(ma.Schema):
    # Explicit field declarations (fixes KeyError: 'id')
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    price = fields.Float(required=True)
    description = fields.Str(allow_none=True)
    image_filename = fields.Str(allow_none=True)

    # Computed URL like "/static/uploads/<filename>"
    image_url = fields.Method("get_image_url")

    def get_image_url(self, obj):
        filename = getattr(obj, "image_filename", None)
        if not filename:
            return None
        return url_for("static", filename=f"uploads/{filename}")

    class Meta:
        unknown = EXCLUDE
        ordered = True

# -----------------------------
# User
# -----------------------------
class UserSchema(ma.Schema):
    id = fields.Int(dump_only=True)
    # Add username here if your model has it
    email = fields.Email(required=True)

    class Meta:
        unknown = EXCLUDE
        ordered = True

# -----------------------------
# Order
# -----------------------------
class OrderSchema(ma.Schema):
    id = fields.Int(dump_only=True)
    user_id = fields.Int(required=True)
    total = fields.Float()

    # Simple nested list of products
    products = fields.List(fields.Nested(ProductSchema))

    # If you have quantities via an association table, expose them here
    items = fields.Method("get_items")

    def get_items(self, obj):
        """
        Returns [{"product": <Product>, "quantity": <int>}, ...]
        Prefers an association relationship like obj.order_products where each
        item has .product and .quantity. Falls back to products with qty=1.
        """
        # Association object path (e.g., Order.order_products relationship)
        if hasattr(obj, "order_products") and obj.order_products:
            pschema = ProductSchema()
            out = []
            for op in obj.order_products:
                product = getattr(op, "product", None)
                qty = getattr(op, "quantity", 1)
                if product is not None:
                    out.append({
                        "product": pschema.dump(product),
                        "quantity": int(qty if qty is not None else 1),
                    })
            return out

        # Fallback: plain many-to-many without quantities
        if hasattr(obj, "products") and obj.products:
            pschema = ProductSchema(many=True)
            return [{"product": p, "quantity": 1} for p in pschema.dump(obj.products)]

        return []

    class Meta:
        unknown = EXCLUDE
        ordered = True




