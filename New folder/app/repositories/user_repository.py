
from flask import current_app
from .db import get_driver
from .user_sync_repository import upsert_user_by_auth0id


def create_user(firstname, lastname, email, phone, password_hash):
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')
    # Use None to connect to default database if custom database fails
    try:
        with driver.session(database=db) as session:
            result = session.run(
                "CREATE (u:User {email:$email, firstname:$firstname, lastname:$lastname, phone:$phone, password:$password, passwordHash:$password}) RETURN u",
                email=email, firstname=firstname, lastname=lastname, phone=phone, password=password_hash
            )
            return result.single()
    except Exception:
        # Fallback to default database
        with driver.session() as session:
            result = session.run(
                "CREATE (u:User {email:$email, firstname:$firstname, lastname:$lastname, phone:$phone, password:$password, passwordHash:$password}) RETURN u",
                email=email, firstname=firstname, lastname=lastname, phone=phone, password=password_hash
            )
            return result.single()


def find_user_by_email(email):
    driver = get_driver()
    db = current_app.config.get('NEO4J_DATABASE')
    # Use None to connect to default database if custom database fails
    try:
        with driver.session(database=db) as session:
            result = session.run(
                """
                MATCH (u:User)
                WHERE toLower(u.email) = $email
                RETURN u.email AS email, u.firstname AS firstname, u.lastname AS lastname, u.phone AS phone, u.password AS password
                LIMIT 1
                """,
                email=email
            )
            return result.single()
    except Exception:
        # Fallback to default database
        with driver.session() as session:
            result = session.run(
                """
                MATCH (u:User)
                WHERE toLower(u.email) = $email
                RETURN u.email AS email, u.firstname AS firstname, u.lastname AS lastname, u.phone AS phone, u.password AS password
                LIMIT 1
                """,
                email=email
            )
            return result.single()
