import os
from dotenv import load_dotenv

load_dotenv()


def _jwt_secret_with_min_length(secret, min_length=32):
    if len(secret) >= min_length:
        return secret
    return (secret + ('_' * min_length))[:min_length]


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-me')
    JWT_SECRET = _jwt_secret_with_min_length(
        os.getenv('JWT_SECRET', 'jwt-secret-change-me-please-update')
    )
    JWT_EXPIRATION_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', '24'))
    SESSION_CACHE_ENABLED = os.getenv('SESSION_CACHE_ENABLED', 'true').lower() in ('1', 'true', 'yes', 'on')
    SESSION_CACHE_FAIL_OPEN = os.getenv('SESSION_CACHE_FAIL_OPEN', 'true').lower() in ('1', 'true', 'yes', 'on')
    SESSION_CACHE_PREFIX = os.getenv('SESSION_CACHE_PREFIX', 'session')
    REDIS_URL = os.getenv('REDIS_URL', '').strip()
    REDIS_HOST = os.getenv('REDIS_HOST', '127.0.0.1')
    REDIS_PORT = int(os.getenv('REDIS_PORT', '6379'))
    REDIS_DB = int(os.getenv('REDIS_DB', '0'))
    REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', '').strip() or None
    NEO4J_URI = os.getenv('NEO4J_URI', 'neo4j://127.0.0.1:7687')
    NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
    NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'neo4j')
    NEO4J_DATABASE = os.getenv('NEO4J_DATABASE', 'neo4j')
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            'CORS_ORIGINS',
            'http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173'
        ).split(',')
        if origin.strip()
    ]

    # Auth0 config
    AUTH0_DOMAIN = os.getenv('AUTH0_DOMAIN') or os.getenv('AUTH0_ISSUER_BASE_URL') or 'YOUR_AUTH0_DOMAIN'
    AUTH0_AUDIENCE = os.getenv('AUTH0_AUDIENCE') or os.getenv('AUTH0_API_AUDIENCE') or 'YOUR_AUTH0_AUDIENCE'
