import os
import jwt
import bcrypt
import logging
from datetime import datetime, timedelta
from functools import wraps
import azure.functions as func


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
        'exp': datetime.utcnow() + timedelta(hours=expire_hours),
        'iat': datetime.utcnow()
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


def require_auth(func):
    """Decorator to require authentication for HTTP functions"""
    @wraps(func)
    def wrapper(req: func.HttpRequest, *args, **kwargs):
        token = get_auth_header(req)
        
        if not token:
            return func.HttpResponse(
                json.dumps({'error': 'Authentication required'}),
                status_code=401
            )
        
        try:
            user_data = verify_jwt_token(token)
            # Add user data to request for use in handler
            req.user = user_data
            return func(req, *args, **kwargs)
        except ValueError as e:
            return func.HttpResponse(
                json.dumps({'error': str(e)}),
                status_code=401
            )
    
    return wrapper


import json