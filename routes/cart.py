from decimal import Decimal
from money_utils import calculate_subtotal, round_money
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, CartItem, Product

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/api/cart', methods=['GET'])
@jwt_required()
def get_cart():
    user_id = get_jwt_identity()
    items = CartItem.query.filter_by(user_id=user_id).all()
    
    total = Decimal('0')
    cart_items = []
    for item in items:
        product = db.session.get(Product, item.product_id)
        if product:
            subtotal = calculate_subtotal(product.price, item.quantity)
            total += subtotal
            cart_items.append({
                'cart_item_id': item.id,
                'product': product.to_dict(),
                'quantity': item.quantity,
                'subtotal': round_money(subtotal)
            })

    return jsonify({'cart': cart_items, 'total': round_money(total)}), 200


@cart_bp.route('/api/cart', methods=['POST'])
@jwt_required()
def add_to_cart():
    user_id = get_jwt_identity()
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or type(data.get('product_id')) is not int or data['product_id'] <= 0:
        return jsonify({'message': 'Product ID is required'}), 400

    quantity = data.get('quantity', 1)

    if type(quantity) is not int or not 1 <= quantity <= 1000000:
        return jsonify({'message': 'Invalid cart quantity'}), 400

    product = db.get_or_404(Product, data['product_id'])

    if product.stock < 1:
        return jsonify({'message': 'Product out of stock'}), 400

    existing = CartItem.query.filter_by(
        user_id=user_id,
        product_id=data['product_id']
    ).first()

    current_quantity = existing.quantity if existing else 0

    if current_quantity + quantity > product.stock:
        return jsonify({'message': 'Requested quantity exceeds available stock'}), 400

    if existing:
        existing.quantity += quantity
    else:
        item = CartItem(
            user_id=user_id,
            product_id=data['product_id'],
            quantity=quantity
        )
        db.session.add(item)

    db.session.commit()
    return jsonify({'message': 'Item added to cart'}), 201


@cart_bp.route('/api/cart/<int:item_id>', methods=['DELETE'])
@jwt_required()
def remove_from_cart(item_id):
    user_id = get_jwt_identity()
    item = CartItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Item removed from cart'}), 200


@cart_bp.route('/api/cart/<int:item_id>', methods=['PUT'])
@jwt_required()
def update_cart_item(item_id):
    user_id = get_jwt_identity()

    item = CartItem.query.filter_by(
        id=item_id, user_id=user_id
    ).first_or_404()

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({'message': 'A JSON object is required'}), 400

    quantity = data.get('quantity')

    if type(quantity) is not int or not 1 <= quantity <= 1000000:
        return jsonify({'message': 'Invalid cart quantity'}), 400

    product = db.session.get(Product, item.product_id)

    if not product:
        return jsonify({'message': 'Product no longer exists'}), 404

    if quantity > product.stock:
        return jsonify({'message': 'Requested quantity exceeds available stock'}), 400

    item.quantity = quantity
    db.session.commit()

    return jsonify({
        'message': 'Cart quantity updated',
        'cart_item': item.to_dict()
    }), 200
