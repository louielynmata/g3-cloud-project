import os
import re
import uuid
import requests
import logging
import azure.functions as func
from datetime import datetime, timezone
from utils.middleware import get_cors_headers, json_response, handle_cors_preflight
from utils.auth_utils import hash_password, verify_password, generate_jwt_token, verify_jwt_token, get_auth_header
from utils.database import db

def register_auth_functions(app: func.FunctionApp):
    """Register authentication HTTP functions"""
    
    @app.route(route="auth/register", methods=["POST", "OPTIONS"])
    def register(req: func.HttpRequest) -> func.HttpResponse:
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)
        
        try:
            body = req.get_json()
            email = body.get('email', '').lower().strip()
            password = body.get('password')
            name = body.get('name', '')
            
            # Validation
            if not email or not password:
                return json_response({'error': 'Email and password required'}, 400, req=req)
            
            # Password requirements
            if len(password) < 8:
                return json_response({'error': 'Password must be at least 8 characters'}, 400, req=req)
            
            # Allowed special characters — restricted to a safe, well-known set to avoid
            # shell injection, HTML injection, or encoding surprises.
            ALLOWED_SPECIAL = r'!@#$%^&*()_+\-=\[\]{};:,.<>?'

            if not re.search(r'[A-Z]', password):
                return json_response({'error': 'Password must contain at least one uppercase letter'}, 400, req=req)

            if not re.search(r'[a-z]', password):
                return json_response({'error': 'Password must contain at least one lowercase letter'}, 400, req=req)

            if not re.search(r'\d', password):
                return json_response({'error': 'Password must contain at least one number'}, 400, req=req)

            if not re.search(rf'[{ALLOWED_SPECIAL}]', password):
                return json_response({'error': 'Password must contain at least one special character (!@#$%^&*()_+-=[];:,.<>?{})'}, 400, req=req)

            if re.search(rf'[^A-Za-z\d{ALLOWED_SPECIAL}]', password):
                return json_response({'error': 'Password contains disallowed characters'}, 400, req=req)
                        

            # Basic email format validation — catches obvious garbage before hitting the DB.
            # We use a simple regex, not a full RFC 5321 validator (those are overkill).
            # The HTML input type="email" already does client-side checking, but
            # never trust client-side validation alone.
            if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
                return json_response({'error': 'Invalid email format'}, 400, req=req)

            
            # Check if user exists
            existing_user = db.get_user_by_email(email)
            if existing_user:
                return json_response({'error': 'User already exists'}, 409, req=req)
            
            # Create user
            user_id = str(uuid.uuid4())
            user_data = {
                'id': user_id,
                'email': email,
                'password_hash': hash_password(password),
                'name': name,
                'auth_type': 'email',
                'created_at': datetime.now(timezone.utc).isoformat()
            }
            
            db.create_user(user_data)
            
            # Generate token
            token = generate_jwt_token(user_id, email, name)
            
            return json_response({
                'success': True,
                'token': token,
                'user': {
                    'id': user_id,
                    'email': email,
                    'name': name
                }
            }, req=req)
            
        except Exception as e:
            logging.error(f'Registration error: {e}')
            return json_response({'error': 'Registration failed'}, 500, req=req)
    
    @app.route(route="auth/login", methods=["POST", "OPTIONS"])
    def login(req: func.HttpRequest) -> func.HttpResponse:
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)
        
        try:
            body = req.get_json()
            email = body.get('email', '').lower().strip()
            password = body.get('password')
            
            # Get user
            user = db.get_user_by_email(email)
            if not user:
                return json_response({'error': 'Invalid credentials'}, 401, req=req)
            
            # Verify password
            if not verify_password(password, user.get('password_hash', '')):
                return json_response({'error': 'Invalid credentials'}, 401, req=req)
            
            # Generate token
            token = generate_jwt_token(user['id'], user['email'], user.get('name', ''))
            
            return json_response({
                'success': True,
                'token': token,
                'user': {
                    'id': user['id'],
                    'email': user['email'],
                    'name': user.get('name', '')
                }
            }, req=req)
            
        except Exception as e:
            logging.error(f'Login error: {e}')
            return json_response({'error': 'Login failed'}, 500, req=req)
    
    @app.route(route="auth/google", methods=["POST", "OPTIONS"])
    def google_auth(req: func.HttpRequest) -> func.HttpResponse:
        """Handle Google OAuth login"""
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)
        
        try:
            body = req.get_json()
            google_token = body.get('token')
            
            if not google_token:
                return json_response({'error': 'Google token required'}, 400, req=req)
            
            # Verify Google token
            google_response = requests.get(
                'https://oauth2.googleapis.com/tokeninfo',
                params={'id_token': google_token}
            )
            
            if google_response.status_code != 200:
                return json_response({'error': 'Invalid Google token'}, 401, req=req)
            
            google_data = google_response.json()

            # CRITICAL: Verify the token was issued for OUR application.
            # The 'aud' field is the Google Client ID the token was issued for.
            expected_client_id = os.environ.get('GOOGLE_CLIENT_ID')
            if expected_client_id and google_data.get('aud') != expected_client_id:
                logging.warning(f"Google token audience mismatch: {google_data.get('aud')}")
                return json_response({'error': 'Invalid Google token audience'}, 401, req=req)

            email = google_data.get('email')
            name = google_data.get('name', '')

            # Make sure the email is verified by Google
            if google_data.get('email_verified') != 'true':
                return json_response({'error': 'Google email not verified'}, 401, req=req)
            
            # Check if user exists
            user = db.get_user_by_email(email)
            
            if not user:
                # Create new user
                user_id = str(uuid.uuid4())
                user_data = {
                    'id': user_id,
                    'email': email,
                    'name': name,
                    'auth_type': 'google',
                    'google_id': google_data.get('sub'),
                    'created_at': datetime.now(timezone.utc).isoformat()
                }
                db.create_user(user_data)
                user = user_data
            else:
                user_id = user['id']
            
            # Generate JWT
            token = generate_jwt_token(user_id, email, name)
            
            return json_response({
                'success': True,
                'token': token,
                'user': {
                    'id': user_id,
                    'email': email,
                    'name': name
                }
            }, req=req)
            
        except Exception as e:
            logging.error(f'Google auth error: {e}')
            return json_response({'error': 'Google authentication failed'}, 500, req=req)
    
    @app.route(route="auth/me", methods=["GET", "OPTIONS"])
    def get_current_user(req: func.HttpRequest) -> func.HttpResponse:
        """Get current authenticated user"""
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)
        
        try:
            token = get_auth_header(req)
            if not token:
                return json_response({'error': 'Authentication required'}, 401, req=req)
            
            user_data = verify_jwt_token(token)
            
            return json_response({
                'user': {
                    'id': user_data['user_id'],
                    'email': user_data['email'],
                    'name': user_data['name']
                }
            }, req=req)
            
        except ValueError as e:
            return json_response({'error': str(e)}, 401, req=req)
        except Exception as e:
            logging.error(f'Get user error: {e}')
            return json_response({'error': 'Failed to get user'}, 500, req=req)
    
    @app.route(route="auth/logout", methods=["POST", "OPTIONS"])
    def logout(req: func.HttpRequest) -> func.HttpResponse:
        """Logout (client-side token removal, but we can add server-side invalidation later)"""
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)
        
        return json_response({'success': True, 'message': 'Logged out successfully'}, req=req)