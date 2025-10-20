from flask import Blueprint, request, jsonify
from app import db
from models import Category, category_schema, categories_schema

categories_bp = Blueprint('categories_bp', __name__)

# Create category
@categories_bp.route('/categories', methods=['POST'])
def add_category():
    name = request.json.get('name')
    if not name:
        return jsonify({'error': 'Category name required'}), 400

    if Category.query.filter_by(name=name).first():
        return jsonify({'error': 'Category already exists'}), 400

    new_category = Category(name=name)
    db.session.add(new_category)
    db.session.commit()

    return category_schema.jsonify(new_category), 201


# Get all categories
@categories_bp.route('/categories', methods=['GET'])
def get_categories():
    all_categories = Category.query.all()
    return categories_schema.jsonify(all_categories), 200

