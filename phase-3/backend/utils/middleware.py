import os
import json
import logging


def get_cors_headers():
    """Get CORS headers for frontend access"""
    origins = os.environ.get('ALLOWED_ORIGINS', '*')
    # If multiple origins, use the first one or implement origin checking
    origin = origins.split(',')[0] if ',' in origins else origins
    
    return {
        'Access-Control-Allow-Origin': origin,
        'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type, Authorization',
        'Access-Control-Allow-Credentials': 'true',
        'Content-Type': 'application/json'
    }


def handle_cors_preflight():
    """Handle CORS preflight request"""
    import azure.functions as func
    return func.HttpResponse(status_code=204, headers=get_cors_headers())


def json_response(data, status_code=200):
    """Create JSON response with CORS headers"""
    import azure.functions as func
    return func.HttpResponse(
        json.dumps(data),
        status_code=status_code,
        headers=get_cors_headers()
    )


def error_response(message, status_code=500):
    """Create error response"""
    return json_response({'error': message}, status_code)