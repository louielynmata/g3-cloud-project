import azure.functions as func
import logging
import os
import json
import time
from dotenv import load_dotenv

from utils.blob_storage import download_csv_from_blob
from utils.data_processor import process_diet_data

# Load environment variables from .env file
load_dotenv()

# Initialize the Function App (v2 model)
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# CORS headers
def get_cors_headers(req: func.HttpRequest):
    """
    Dynamically return the correct CORS origin based on the request.
    Supports multiple allowed origins.
    """

    allowed_origins = os.environ.get("ALLOWED_ORIGINS", "*")

    # Convert comma-separated string → list
    allowed_list = [origin.strip() for origin in allowed_origins.split(",")]

    # Get origin from request headers
    request_origin = req.headers.get("origin")

    # Default fallback
    origin_to_use = "*"

    # If request origin is in allowed list → allow it
    if request_origin in allowed_list:
        origin_to_use = request_origin

    return {
        "Access-Control-Allow-Origin": origin_to_use,
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization",
        "Content-Type": "application/json"
    }


@app.route(route="analyze", methods=["GET", "POST", "OPTIONS"])
def analyze_diets(req: func.HttpRequest) -> func.HttpResponse:
    """
    Main HTTP trigger function that:
    1. Downloads CSV from Azure Blob Storage
    2. Processes diet data
    3. Returns JSON with labels, calories_by_diet, weight_trend, protein_distribution, execution_time
    """
    start_time = time.time()
    logging.info(f'Processing {req.method} request to /api/analyze')
    
    # Handle CORS preflight
    if req.method == 'OPTIONS':
        return func.HttpResponse(
            status_code=204,
            headers=get_cors_headers(req)
        )
    
    try:
        # Download CSV from Azure Blob Storage
        logging.info('Downloading CSV from Azure Blob Storage...')
        csv_content = download_csv_from_blob()
        
        # Process data
        logging.info('Processing diet data...')
        result = process_diet_data(csv_content)
        
        # Calculate execution time in milliseconds
        execution_time = int((time.time() - start_time) * 1000)
        
        # Build final response matching expected format
        response = {
            "labels": result["labels"],
            "calories_by_diet": result["calories_by_diet"],
            "weight_trend": result["weight_trend"],
            "protein_distribution": result["protein_distribution"],
            "execution_time": execution_time
        }
        
        logging.info(f'Analysis complete in {execution_time}ms')
        logging.info(f'Response: {json.dumps(response)}')
        
        return func.HttpResponse(
            json.dumps(response),
            status_code=200,
            headers=get_cors_headers(req)
        )
        
    except Exception as e:
        logging.error(f'Error in analyze_diets function: {str(e)}')
        
        execution_time = int((time.time() - start_time) * 1000)
        
        error_response = {
            "error": str(e),
            "execution_time": execution_time
        }
        
        return func.HttpResponse(
            json.dumps(error_response),
            status_code=500,
            headers=get_cors_headers(req)
        )


@app.route(route="health", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """
    Health check endpoint to verify function is running
    """
    health_response = {
        "status": "healthy",
        "storage_configured": bool(os.environ.get('STORAGE_CONNECTION_STRING')),
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    }
    
    return func.HttpResponse(
        json.dumps(health_response),
        status_code=200,
        headers=get_cors_headers(req)
    )