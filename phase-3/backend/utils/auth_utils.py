import os
import jwt
import bcrypt
import logging
from datetime import datetime, timedelta, timezone
from functools import wraps
import azure.functions as func
import json
from utils.middleware import json_response

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def generate_jwt_token(user_id: str, email: str, name: str) -> str:
    """Generate JWT token"""
    # Fail hard at the point of use — never silently use a known fallback.
    secret = os.environ.get('JWT_SECRET')
    if not secret:
        raise RuntimeError(
            'JWT_SECRET is not configured. '
            'Set it in Azure App Settings (Configuration > Application Settings).'
        )
    expire_hours = int(os.environ.get('JWT_EXPIRE_HOURS', 24))
    
    payload = {
        'user_id': user_id,
        'email': email,
        'name': name,
        'exp': datetime.now(timezone.utc) + timedelta(hours=expire_hours),
        'iat': datetime.now(timezone.utc)
    }
    
    return jwt.encode(payload, secret, algorithm='HS256')


def verify_jwt_token(token: str) -> dict:
    """Verify and decode JWT token"""
    secret = os.environ.get('JWT_SECRET')
    if not secret:
        raise RuntimeError(
            'JWT_SECRET is not configured. '
            'Set it in Azure App Settings (Configuration > Application Settings).'
        )
    try:
        return jwt.decode(token, secret, algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        raise ValueError('Token has expired')
    except jwt.InvalidTokenError:
        raise ValueError('Invalid token')


def get_auth_header(req: func.HttpRequest) -> str:
    """Extract token from Authorization header"""
    auth_header = req.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        return auth_header[7:]
    return None


def require_auth(req: func.HttpRequest):
    """
    Validate authentication on a request directly.
    
    Returns an HttpResponse (401) if auth fails, or None if OK.
    
    Usage in handlers:
        auth_error = require_auth(req)
        if auth_error:
            return auth_error
        # continue with handler logic...
    """
    token = get_auth_header(req)

    if not token:
        return json_response(
            {'error': 'Authentication required'},
            status_code=401,
            req=req
        )

    try:
        verify_jwt_token(token)
        return None   # None means auth passed — handler continues normally
    except ValueError as e:
        return json_response(
            {'error': str(e)},
            status_code=401,
            req=req
        )



