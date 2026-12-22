import time
from collections import defaultdict
from functools import wraps
from flask import current_app, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from ..extensions import db
from ..models import AuditLog, User

_RATE_BUCKETS = defaultdict(list)


def _serializer():
    return URLSafeTimedSerializer(
        current_app.config['SECRET_KEY'],
        salt=current_app.config['TOKEN_SALT'],
    )


def issue_token(user):
    return _serializer().dumps({
        'uid': user.id,
        'role': user.role.name if user.role else 'student',
    })


def verify_token(token):
    try:
        return _serializer().loads(token, max_age=current_app.config['TOKEN_MAX_AGE'])
    except (BadSignature, SignatureExpired):
        return None


def get_bearer_token():
    auth = request.headers.get('Authorization', '')
    if auth.startswith('Bearer '):
        return auth.split(' ', 1)[1].strip()
    return None


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = get_bearer_token()
        payload = verify_token(token) if token else None
        if not payload:
            return jsonify({'success': False, 'error': 'Authentication required'}), 401

        user = db.session.get(User, payload['uid'])
        if not user or not user.is_active:
            return jsonify({'success': False, 'error': 'Account inactive or not found'}), 401

        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper


def require_roles(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        @require_auth
        def wrapper(*args, **kwargs):
            user_role = g.current_user.role.name if g.current_user.role else 'student'
            if user_role not in allowed_roles:
                return jsonify({'success': False, 'error': 'Forbidden for your role'}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def rate_limit(max_requests=60, window_seconds=60):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{request.remote_addr}:{request.endpoint}"
            now = time.time()
            recent = [t for t in _RATE_BUCKETS[key] if now - t < window_seconds]
            if len(recent) >= max_requests:
                return jsonify({'success': False, 'error': 'Rate limit exceeded'}), 429
            recent.append(now)
            _RATE_BUCKETS[key] = recent
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def log_audit(action, resource='', user_id=None):
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        ip_address=request.remote_addr or '',
    )
    db.session.add(entry)
    db.session.commit()
