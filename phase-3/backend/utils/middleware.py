import os
import json
import logging


def get_cors_headers(req=None):
    """
    Get CORS headers. Must echo back the request's Origin if it's in the allowlist.
    Browsers reject a hardcoded origin that doesn't match the actual request origin.
    """
    # ALLOWED_ORIGINS must be explicitly set in Azure App Settings.
    # Format: "https://your-app.azurestaticapps.net" or comma-separated for multiple.
    allowed = os.environ.get('ALLOWED_ORIGINS')
    if not allowed:
        raise RuntimeError(
            'ALLOWED_ORIGINS is not configured. '
            'Set it in Azure App Settings to your frontend URL.'
        )
    
    # If wildcard, just return it (no credentials support with *)
    if allowed == '*':
        return {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization',
            'Content-Type': 'application/json'
        }
    
    # Build a set of allowed origins from the comma-separated env var
    # e.g. "http://localhost:5173,https://your-app.azurestaticapps.net"
    allowed_set = {o.strip() for o in allowed.split(',')}
    
    # Read the actual Origin header from the incoming request
    request_origin = req.headers.get('Origin', '') if req else ''
    
    # Echo back the request origin only if it's in our allowlist
    # If not in list, return the first configured origin as a safe default
    if request_origin in allowed_set:
        cors_origin = request_origin          # ← correct: echo what the browser sent
    else:
        cors_origin = next(iter(allowed_set)) # ← fallback (browser will still reject if mismatch)
    
    return {
        'Access-Control-Allow-Origin': cors_origin,
        'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type, Authorization',
        'Access-Control-Allow-Credentials': 'true',  # required for JWT cookies/headers
        'Content-Type': 'application/json'
    }



def handle_cors_preflight(req=None):
    """Handle CORS preflight request"""
    import azure.functions as func
    return func.HttpResponse(status_code=204, headers=get_cors_headers(req))


def json_response(data, status_code=200, req=None):
    """Create JSON response with CORS headers"""
    import azure.functions as func
    return func.HttpResponse(
        json.dumps(data),
        status_code=status_code,
        headers=get_cors_headers(req)
    )


def error_response(message, status_code=500, req=None):
    """Create error response"""
    return json_response({'error': message}, status_code, req)