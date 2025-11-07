from marshmallow import fields
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from .extensions import ma
from .models import Inventory, Customer

class LoginSchema(ma.Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)

login_schema = LoginSchema()

class InventorySchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Inventory
        load_instance = True
        include_fk = True

inventory_schema = InventorySchema()
inventories_schema = InventorySchema(many=True)

class CustomerPublicSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Customer
        load_instance = False
        exclude = ("password_hash",)

customers_public_schema = CustomerPublicSchema(many=True)
