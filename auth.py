from rate_limits import limiter
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, get_jwt_identity
from functools import wraps
import re
from models import db, User
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('auth', __name__)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        user_id = get_jwt_identity()
        user = db.session.get(User, user_id)
        if not user or user.role != 'admin':
            return jsonify({'message': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    return wrapper

@auth_bp.route('/api/register', methods=['POST'])
@limiter.limit('5 per minute')
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({'message': 'A JSON object is required'}), 400

    for field in ('username', 'email', 'password'):
        if not isinstance(data.get(field), str) or not data[field].strip():
            return jsonify({'message': f'Valid {field} is required'}), 400

    data['username'] = data['username'].strip()
    data['email'] = data['email'].strip().lower()

    if not 3 <= len(data['username']) <= 80:
        return jsonify({'message': 'Username must contain 3 to 80 characters'}), 400

    if len(data['email']) > 100 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', data['email']):
        return jsonify({'message': 'Invalid email address'}), 400

    if not 8 <= len(data['password']) <= 128:
        return jsonify({'message': 'Password must contain 8 to 128 characters'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 400

    hashed = generate_password_hash(data['password'])
    user = User(
        username=data['username'],
        email=data['email'],
        password=hashed,
        role='customer'
    )
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Account details already exist'}), 409

    return jsonify({'message': 'User registered successfully'}), 201


@auth_bp.route('/api/login', methods=['POST'])
@limiter.limit('10 per minute')
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not isinstance(data.get('username'), str) or not isinstance(data.get('password'), str) or not data['username'].strip() or not data['password'].strip() or len(data['username']) > 80 or len(data['password']) > 128:
        return jsonify({'message': 'Username and password are required'}), 400

    user = User.query.filter_by(username=data['username'].strip()).first()

    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({'message': 'Invalid credentials'}), 401

    token = create_access_token(identity=str(user.id))

    return jsonify({
        'token': token,
        'message': 'Login successful',
        'user': user.to_dict()
    }), 200
