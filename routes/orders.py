from decimal import Decimal
from money_utils import calculate_subtotal, round_money
import math
from sqlalchemy.exc import SQLAlchemyError
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Order, CartItem, Product

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/api/orders', methods=['POST'])
@jwt_required()
def place_order():
    user_id = get_jwt_identity()
    cart_items = CartItem.query.filter_by(user_id=user_id).all()

    if not cart_items:
        return jsonify({'message': 'Cart is empty'}), 400

    total = Decimal('0')

    try:
        for item in cart_items:
            if type(item.quantity) is not int or not 1 <= item.quantity <= 1000000:
                db.session.rollback()
                return jsonify({'message': 'Invalid stored cart quantity'}), 400

            product = db.session.get(Product, item.product_id)

            if not product:
                db.session.rollback()
                return jsonify({'message': 'Product no longer exists'}), 400

            if not math.isfinite(product.price) or product.price <= 0:
                db.session.rollback()
                return jsonify({'message': 'Invalid product price'}), 400

            updated = Product.query.filter(
                Product.id == item.product_id,
                Product.stock >= item.quantity
            ).update(
                {Product.stock: Product.stock - item.quantity},
                synchronize_session=False
            )

            if updated != 1:
                db.session.rollback()
                return jsonify({'message': 'Insufficient available stock'}), 400

            total += calculate_subtotal(product.price, item.quantity)

        order = Order(
            user_id=user_id,
            total_price=round_money(total)
        )

        db.session.add(order)

        for item in cart_items:
            db.session.delete(item)

        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({'message': 'Checkout could not be completed'}), 500

    return jsonify({
        'message': 'Order placed successfully',
        'order': order.to_dict()
    }), 201


@orders_bp.route('/api/orders', methods=['GET'])
@jwt_required()
def get_orders():
    user_id = get_jwt_identity()
    orders = Order.query.filter_by(user_id=user_id).all()
    return jsonify({'orders': [o.to_dict() for o in orders]}), 200


@orders_bp.route('/api/orders/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    user_id = get_jwt_identity()
    order = Order.query.filter_by(id=order_id, user_id=user_id).first_or_404()
    return jsonify(order.to_dict()), 200
