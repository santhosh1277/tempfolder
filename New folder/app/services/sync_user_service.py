from ..repositories.user_repository import upsert_user_by_auth0id
from datetime import datetime

def sync_user(auth0_id, email, first_name=None, last_name=None, full_name=None, picture=None, email_verified=None):
    now = datetime.utcnow().isoformat()
    user = upsert_user_by_auth0id(
        auth0_id=auth0_id,
        email=email,
        first_name=first_name,
        last_name=last_name,
        full_name=full_name,
        picture=picture,
        email_verified=email_verified,
        last_login_at=now
    )
    return user
