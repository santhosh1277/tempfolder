from flask import Blueprint, request, jsonify, g
from ..auth_middleware import auth0_jwt_required
from ..services.sync_user_service import sync_user
import logging

sync_user_bp = Blueprint('sync_user', __name__)
logger = logging.getLogger("sync_user")

@sync_user_bp.route('/auth/sync-user', methods=['POST'])
@auth0_jwt_required
def sync_user_endpoint():
    try:
        claims = g.auth0_claims

        auth0_id = claims.get("sub")
        if not auth0_id:
            return jsonify({"error": "Missing sub claim"}), 400

        email = claims.get("email")  # optional
        name = claims.get("name")
        picture = claims.get("picture")
        email_verified = claims.get("email_verified", False)

        first_name = claims.get("given_name")
        last_name = claims.get("family_name")

        user = sync_user(
            auth0_id=auth0_id,
            email=email,
            first_name=first_name,
            last_name=last_name,
            full_name=name,
            picture=picture,
            email_verified=email_verified
        )

        return jsonify({"success": True, "user": user}), 200

    except Exception:
        logger.exception("Error in sync-user endpoint")
        return jsonify({"error": "Server error"}), 500