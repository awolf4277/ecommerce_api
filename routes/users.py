from flask import Blueprint, request
from models import db, User
from schemas import UserSchema

bp = Blueprint("users", __name__)
user_schema = UserSchema()
users_schema = UserSchema(many=True)

@bp.get("/")
def list_users():
    return users_schema.jsonify(User.query.order_by(User.id).all())

@bp.post("/")
def create_user():
    data = request.get_json(force=True)
    payload = user_schema.load(data)
    obj = User(**payload)
    db.session.add(obj)
    db.session.commit()
    return user_schema.jsonify(obj), 201



