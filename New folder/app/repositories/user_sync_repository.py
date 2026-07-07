from flask import current_app
from .db import get_driver

def upsert_user_by_auth0id(auth0_id, email, first_name=None, last_name=None, full_name=None, picture=None, email_verified=None, last_login_at=None):
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')
    query = '''
    MERGE (u:User {auth0Id: $auth0_id})
    ON CREATE SET u.email = $email, u.firstName = $first_name, u.lastName = $last_name, u.fullName = $full_name, u.picture = $picture, u.emailVerified = $email_verified, u.lastLoginAt = $last_login_at
    ON MATCH SET u.email = $email, u.firstName = $first_name, u.lastName = $last_name, u.fullName = $full_name, u.picture = $picture, u.emailVerified = $email_verified, u.lastLoginAt = $last_login_at
    RETURN u
    '''
    params = {
        'auth0_id': auth0_id,
        'email': email,
        'first_name': first_name,
        'last_name': last_name,
        'full_name': full_name,
        'picture': picture,
        'email_verified': email_verified,
        'last_login_at': last_login_at
    }
    try:
        with driver.session(database=db) as session:
            result = session.run(query, **params)
            record = result.single()
            return dict(record['u']) if record else None
    except Exception:
        with driver.session() as session:
            result = session.run(query, **params)
            record = result.single()
            return dict(record['u']) if record else None
