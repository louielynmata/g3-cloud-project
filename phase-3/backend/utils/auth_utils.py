import os
import jwt
import bcrypt
import logging
from datetime import datetime, timedelta, timezone
from functools import wraps
import azure.functions as func
import json

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


def generate_jwt_token(user_id: str, email: str, name: str) -> str:
    """Generate JWT token"""
    secret = os.environ.get('JWT_SECRET', 'default-secret-change-this')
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
    secret = os.environ.get('JWT_SECRET', 'default-secret-change-this')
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


def require_auth(fn):
    """
    Decorator to require authentication.
    
    The mental model: We can't mutate `req` (Azure's HttpRequest is immutable).
    Instead we pass `user_data` as an explicit keyword argument.
    
    Usage in any route function:
        @require_auth
        def my_route(req, user_data=None):
            user_id = user_data['user_id']
    """
    @wraps(fn)
    def wrapper(req: func.HttpRequest, *args, **kwargs):
        token = get_auth_header(req)
        
        if not token:
            return func.HttpResponse(
                json.dumps({'error': 'Authentication required'}),
                status_code=401,
                headers={'Content-Type': 'application/json'}
            )
        
        try:
            # Decode and verify the JWT — returns the payload dict
            user_data = verify_jwt_token(token)
            # Pass user_data as an explicit keyword arg to the wrapped function
            return fn(req, *args, user_data=user_data, **kwargs)
        except ValueError as e:
            return func.HttpResponse(
                json.dumps({'error': str(e)}),
                status_code=401,
                headers={'Content-Type': 'application/json'}
            )
    
    return wrapper


