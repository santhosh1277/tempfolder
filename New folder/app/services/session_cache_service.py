import json
import logging
from datetime import datetime, timezone

from flask import current_app
from redis import Redis
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)


_redis_client = None


def is_enabled():
    return bool(current_app.config.get('SESSION_CACHE_ENABLED', True))


def should_fail_open():
    return bool(current_app.config.get('SESSION_CACHE_FAIL_OPEN', True))


def _ttl_seconds():
    hours = int(current_app.config.get('JWT_EXPIRATION_HOURS', 24))
    return max(1, hours * 3600)


def _session_key(session_id):
    prefix = current_app.config.get('SESSION_CACHE_PREFIX', 'session')
    return f"{prefix}:{session_id}"


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def get_client():
    global _redis_client
    if _redis_client is not None:
        return _redis_client

    redis_url = current_app.config.get('REDIS_URL', '')
    if redis_url:
        _redis_client = Redis.from_url(redis_url, decode_responses=True)
    else:
        _redis_client = Redis(
            host=current_app.config.get('REDIS_HOST', '127.0.0.1'),
            port=current_app.config.get('REDIS_PORT', 6379),
            db=current_app.config.get('REDIS_DB', 0),
            password=current_app.config.get('REDIS_PASSWORD', None),
            decode_responses=True
        )
    return _redis_client


def register_session(session_id, email):
    if not is_enabled() or not session_id:
        return True

    payload = {
        'email': (email or '').strip().lower(),
        'created_at': _now_iso()
    }

    try:
        get_client().setex(
            _session_key(session_id),
            _ttl_seconds(),
            json.dumps(payload)
        )
        return True
    except RedisError:
        logger.exception("Failed to register JWT session in Redis")
        return should_fail_open()


def is_session_active(session_id, email=''):
    if not is_enabled() or not session_id:
        return True

    try:
        raw = get_client().get(_session_key(session_id))
    except RedisError:
        logger.exception("Failed to read JWT session from Redis")
        return should_fail_open()

    if not raw:
        return False

    if email:
        raw_text = raw.decode('utf-8') if isinstance(raw, bytes) else str(raw)
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError:
            logger.warning("Corrupt Redis session payload for session_id=%s", session_id)
            return False

        cached_email = (payload.get('email') or '').strip().lower()
        requested_email = email.strip().lower()
        if cached_email != requested_email:
            return False

    return True


def revoke_session(session_id):
    if not is_enabled() or not session_id:
        return True

    try:
        get_client().delete(_session_key(session_id))
        return True
    except RedisError:
        logger.exception("Failed to revoke JWT session from Redis")
        return should_fail_open()
