import jwt, bcrypt, uuid
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, current_app
from database import db, User
from middleware.auth_middleware import token_required

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    """POST /api/auth/register"""
    data = request.get_json()
    name  = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    phone = data.get('phone', '')
    role  = data.get('role', 'user')

    if not name or not email or not password:
        return jsonify({'error': 'Name, email and password are required'}), 400
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409

    # Only allow user/organizer via register; admin created manually
    if role not in ('user', 'organizer'):
        role = 'user'

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    user = User(id=str(uuid.uuid4()), name=name, email=email,
                password=hashed, role=role, phone=phone)
    db.session.add(user)
    db.session.commit()

    token = _generate_token(user)
    return jsonify({'message': 'Registration successful', 'token': token, 'user': user.to_dict()}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """POST /api/auth/login"""
    data = request.get_json()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.checkpw(password.encode(), user.password.encode()):
        return jsonify({'error': 'Invalid email or password'}), 401

    token = _generate_token(user)
    return jsonify({'message': f'Welcome back, {user.name}!', 'token': token, 'user': user.to_dict()})


@auth_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """GET /api/auth/profile  (requires token)"""
    return jsonify({'user': current_user.to_dict()})


@auth_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """PUT /api/auth/profile  (requires token)"""
    data = request.get_json()
    if 'name'  in data: current_user.name  = data['name'].strip()
    if 'phone' in data: current_user.phone = data['phone'].strip()
    db.session.commit()
    return jsonify({'message': 'Profile updated', 'user': current_user.to_dict()})


@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password(current_user):
    """POST /api/auth/change-password  (requires token)"""
    data = request.get_json()
    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')

    if not bcrypt.checkpw(old_password.encode(), current_user.password.encode()):
        return jsonify({'error': 'Current password is incorrect'}), 400
    if len(new_password) < 6:
        return jsonify({'error': 'New password must be at least 6 characters'}), 400

    current_user.password = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()
    db.session.commit()
    return jsonify({'message': 'Password changed successfully'})


# ─── Helper ──────────────────────────────────────────────────

def _generate_token(user):
    payload = {
        'user_id': user.id,
        'role':    user.role,
        'exp':     datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
