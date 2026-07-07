from functools import wraps

import jwt
from flask import Blueprint, g, jsonify, request

from ..services import auth_service

auth_bp = Blueprint('auth', __name__)


def _get_str(data, *keys, default=''):
    """Return first non-empty string value from possible payload keys."""
    for key in keys:
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return default


def _generate_jwt_token(email, firstname=''):
    """Create an application JWT token using local HS256 settings."""
    return auth_service.generate_token(email, firstname)


def token_required(f):
    """Decorator to protect routes with JWT authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401

        if token.startswith('Bearer '):
            token = token[7:]

        try:
            data = auth_service.decode_local_token(token, require_active_session=True)
            g.user_email = data['email']
            g.user_firstname = data.get('firstname', '')
            g.jwt_payload = data
            g.jwt_token = token
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401

        return f(*args, **kwargs)
    return decorated


@auth_bp.route('/signup', methods=['POST'])
def signup():
    """Register a new user"""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    firstname = _get_str(data, 'firstname', 'firstName')
    lastname = _get_str(data, 'lastname', 'lastName')
    email = _get_str(data, 'email').lower()
    phone = _get_str(data, 'phone', 'phoneNumber', 'mobile')
    password = data.get('password', '')

    missing_fields = []
    if not firstname:
        missing_fields.append('firstname')
    if not lastname:
        missing_fields.append('lastname')
    if not email:
        missing_fields.append('email')
    if not password:
        missing_fields.append('password')

    if missing_fields:
        return jsonify({
            'error': 'Missing required fields',
            'fields': missing_fields
        }), 400

    try:
        if auth_service.user_exists(email):
            return jsonify({'error': 'Email already registered'}), 409

        auth_service.register_user(firstname, lastname, email, phone, password)
        jwt_token = _generate_jwt_token(email, firstname)
    except Exception:
        return jsonify({'error': 'Unable to complete signup right now'}), 503

    return jsonify({
        'message': 'Signup successful',
        'email': email,
        'jwtToken': jwt_token
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and return JWT token"""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    email = _get_str(data, 'email', 'userEmail').lower()
    password = data.get('password', '')

    if not (email and password):
        return jsonify({'error': 'Email and password required'}), 400

    try:
        auth_result = auth_service.authenticate_user(email, password)
    except Exception:
        return jsonify({'error': 'Authentication service unavailable'}), 503

    if not auth_result:
        return jsonify({'error': 'Invalid credentials'}), 401

    record = auth_result['record']
    jwt_token = auth_result['token']

    return jsonify({
        'message': 'Login successful',
        'jwtToken': jwt_token,
        'user': {
            'email': record['email'],
            'firstname': record.get('firstname'),
            'lastname': record.get('lastname'),
            'phone': record.get('phone')
        }
    }), 200


@auth_bp.route('/profile', methods=['GET'])
@token_required
def profile():
    """Get authenticated user profile"""
    record = auth_service.get_user_profile(g.user_email)

    if not record:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({
        'user': {
            'email': record['email'],
            'firstname': record.get('firstname'),
            'lastname': record.get('lastname'),
            'phone': record.get('phone')
        }
    }), 200


@auth_bp.route('/verify', methods=['GET'])
@token_required
def verify():
    """Verify if token is valid"""
    return jsonify({
        'valid': True,
        'email': g.user_email,
        'firstname': g.user_firstname
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    """Revoke active JWT session in Redis cache."""
    auth_service.revoke_token_session(getattr(g, 'jwt_payload', {}))
    return jsonify({'message': 'Logout successful'}), 200
