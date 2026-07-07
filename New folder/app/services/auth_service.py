from datetime import datetime, timedelta
from uuid import uuid4

import jwt
from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from ..repositories.user_repository import create_user, find_user_by_email
from . import session_cache_service


def user_exists(email):
    return find_user_by_email(email) is not None


def register_user(firstname, lastname, email, phone, password):
    password_hash = generate_password_hash(password)
    create_user(firstname, lastname, email, phone, password_hash)
    return email


def authenticate_user(email, password):
    record = find_user_by_email(email)
    if not record:
        return None

    stored_hash = record['password']
    if not stored_hash:
        return None

    is_valid = False
    # Prefer hashed password validation; fallback to plain-text match for legacy data.
    try:
        is_valid = check_password_hash(stored_hash, password)
    except (ValueError, TypeError):
        is_valid = stored_hash == password

    if not is_valid:
        return None

    token = generate_token(record['email'], record.get('firstname', ''))
    return {
        'record': record,
        'token': token
    }


def get_user_profile(email):
    return find_user_by_email(email)


def generate_token(email, firstname):
    session_id = str(uuid4())
    now = datetime.utcnow()
    payload = {
        'email': email,
        'firstname': firstname,
        'jti': session_id,
        'exp': now + timedelta(hours=current_app.config['JWT_EXPIRATION_HOURS']),
        'iat': now
    }
    token = jwt.encode(payload, current_app.config['JWT_SECRET'], algorithm='HS256')
    if not session_cache_service.register_session(session_id, email):
        raise RuntimeError('Session cache is unavailable')
    return token


def decode_local_token(token, require_active_session=True):
    payload = jwt.decode(
        token,
        current_app.config['JWT_SECRET'],
        algorithms=['HS256']
    )

    email = payload.get('email', '')
    session_id = payload.get('jti', '')

    if require_active_session and not session_id:
        raise jwt.InvalidTokenError('Token is missing session identifier')

    if require_active_session and not session_cache_service.is_session_active(session_id, email=email):
        raise jwt.InvalidTokenError('Session is invalid or expired')

    return payload


def revoke_token_session(payload):
    session_id = payload.get('jti', '') if isinstance(payload, dict) else ''
    return session_cache_service.revoke_session(session_id)
