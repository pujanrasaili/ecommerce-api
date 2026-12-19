from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Product
from auth import admin_required
from product_validation import validate_product

products_bp = Blueprint('products', __name__)

@products_bp.route('/api/products', methods=['GET'])
def get_products():
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    page = request.args.get('page', '1')
    per_page = request.args.get('per_page', '10')

    try:
        page = int(page)
        per_page = int(per_page)
    except (ValueError, TypeError):
        return jsonify({'message': 'Invalid pagination parameters'}), 400

    if not 1 <= page <= 1000000 or not 1 <= per_page <= 100:
        return jsonify({'message': 'Pagination parameters out of range'}), 400

    query = Product.query.order_by(Product.id)

    if category:
        query = query.filter(Product.category.ilike(f'%{category}%'))
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))

    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'products': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page
    }), 200


@products_bp.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    product = db.get_or_404(Product, id)
    return jsonify(product.to_dict()), 200


@products_bp.route('/api/products', methods=['POST'])
@jwt_required()
@admin_required
def add_product():
    data = request.get_json(silent=True)
    error = validate_product(data)

    if error:
        return jsonify({'message': error}), 400

    product = Product(
        name=data['name'],
        description=data.get('description', ''),
        price=data['price'],
        stock=data.get('stock', 0),
        category=data.get('category', '')
    )
    db.session.add(product)
    db.session.commit()

    return jsonify({'message': 'Product added', 'product': product.to_dict()}), 201


@products_bp.route('/api/products/<int:id>', methods=['PUT'])
@jwt_required()
@admin_required
def update_product(id):
    product = db.get_or_404(Product, id)
    data = request.get_json(silent=True)
    error = validate_product(data, partial=True)

    if error:
        return jsonify({'message': error}), 400

    for key, value in data.items():
        setattr(product, key, value)

    db.session.commit()
    return jsonify({'message': 'Product updated', 'product': product.to_dict()}), 200


@products_bp.route('/api/products/<int:id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_product(id):
    product = db.get_or_404(Product, id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'}), 200
