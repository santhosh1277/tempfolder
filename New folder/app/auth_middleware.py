import logging
from functools import wraps
from flask import request, jsonify, current_app, g
import jwt
from jwt import ExpiredSignatureError, InvalidTokenError, PyJWKClient, PyJWKClientError

logger = logging.getLogger("auth0_jwt")

class Auth0JWTError(Exception):
    pass

class Auth0JWTVerifier:
    def __init__(self, domain, audience):
        normalized_domain = (domain or "").strip().removeprefix("https://").removeprefix("http://").rstrip("/")
        self.domain = normalized_domain
        raw_audiences = [a.strip() for a in str(audience or "").split(",") if a.strip()]
        audience_candidates = set()
        for aud in raw_audiences:
            audience_candidates.add(aud)
            audience_candidates.add(aud.rstrip("/"))
            audience_candidates.add(f"{aud.rstrip('/')}/")
        self.audiences = sorted(audience_candidates)
        self.jwks_url = f"https://{self.domain}/.well-known/jwks.json"
        self.jwk_client = PyJWKClient(self.jwks_url)

    def verify(self, token):
        try:
            if token.count(".") != 2:
                raise Auth0JWTError(
                    "Token is not a JWT access token. Request token with Auth0 audience for your API."
                )

            signing_key = self.jwk_client.get_signing_key_from_jwt(token)
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=self.audiences,
                issuer=f"https://{self.domain}/"
            )
            return payload
        except ExpiredSignatureError:
            raise Auth0JWTError("Token expired")
        except (InvalidTokenError, PyJWKClientError, ValueError, KeyError) as e:
            raise Auth0JWTError(f"Invalid token: {str(e)}")
        except Exception as e:
            raise Auth0JWTError(f"JWT verification failed: {str(e)}")

def auth0_jwt_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            logger.info("Missing or invalid Authorization header")
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        domain = current_app.config.get("AUTH0_DOMAIN")
        audience = current_app.config.get("AUTH0_AUDIENCE")
        missing = []
        if not domain or domain.strip() == "YOUR_AUTH0_DOMAIN":
            missing.append("AUTH0_DOMAIN")
        if not audience or audience.strip() == "YOUR_AUTH0_AUDIENCE":
            missing.append("AUTH0_AUDIENCE")
        if missing:
            logger.error("Auth0 config missing: %s", ", ".join(missing))
            return jsonify({
                "error": "Auth0 config missing",
                "missing": missing,
                "hint": "Set values in .env and restart server"
            }), 500

        token = auth_header[7:]
        verifier = Auth0JWTVerifier(domain, audience)
        try:
            payload = verifier.verify(token)
            g.auth0_claims = payload
        except Auth0JWTError as e:
            logger.info(f"JWT verification failed: {e}")
            return jsonify({"error": str(e)}), 401
        return f(*args, **kwargs)
    return decorated
