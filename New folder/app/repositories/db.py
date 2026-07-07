from neo4j import GraphDatabase
from flask import current_app


def init_db(app):
    uri = app.config['NEO4J_URI']
    user = app.config['NEO4J_USER']
    password = app.config['NEO4J_PASSWORD']
    # Increase timeouts and add max connection pool size
    driver = GraphDatabase.driver(
        uri, 
        auth=(user, password),
        connection_timeout=30,  # 30 seconds to establish connection
        max_connection_lifetime=3600,  # 1 hour
        max_connection_pool_size=50,
        connection_acquisition_timeout=60  # 60 seconds to acquire connection
    )
    app.extensions = getattr(app, 'extensions', {})
    app.extensions['neo4j_driver'] = driver


def get_driver():
    return current_app.extensions['neo4j_driver']
