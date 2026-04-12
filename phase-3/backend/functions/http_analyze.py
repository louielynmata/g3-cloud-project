import logging
import time
import azure.functions as func
from utils.middleware import get_cors_headers, json_response, handle_cors_preflight
from utils.cache_manager import cache
from utils.database import db
from utils.blob_storage import download_json_from_blob
from utils.auth_utils import require_auth
    
    

def register_analyze_function(app: func.FunctionApp):
    """Register the analyze HTTP function"""
    
    @app.route(route="analyze", methods=["GET", "POST", "OPTIONS"])
    def analyze_diets(req: func.HttpRequest) -> func.HttpResponse:
        start_time = time.time()
        logging.info(f'Processing {req.method} request to /api/analyze')
        
        # Handle CORS preflight
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)
        
        # Authentication check for GET and POST requests, with error handling
        auth_error = require_auth(req)
        if auth_error:
            return auth_error

        try:
            # STEP 1: Try to get from Redis cache (fastest)
            cached_results = cache.get_analysis_results()
            if cached_results:
                execution_time = int((time.time() - start_time) * 1000)
                logging.info(f'Returning cached results from Redis in {execution_time}ms')
                
                response_data = {
                    **cached_results,
                    'execution_time': execution_time,
                    'source': 'redis_cache'
                }
                return json_response(response_data, req=req)
            
            # STEP 2: Try Cosmos DB cache (fallback)
            cosmos_cache = db.get_cached_analysis()
            if cosmos_cache and 'data' in cosmos_cache:
                execution_time = int((time.time() - start_time) * 1000)
                logging.info(f'Returning cached results from Cosmos DB in {execution_time}ms')
                
                # Also populate Redis for next time
                cache.set_analysis_results(cosmos_cache['data'])
                
                response_data = {
                    **cosmos_cache['data'],
                    'execution_time': execution_time,
                    'source': 'cosmos_cache'
                }
                return json_response(response_data, req=req)
            
            # STEP 3: Try blob storage (pre-computed results)
            try:
                results_blob = download_json_from_blob('analysis_results.json')
                execution_time = int((time.time() - start_time) * 1000)
                logging.info(f'Returning pre-computed results from blob in {execution_time}ms')
                
                # Populate both caches
                cache.set_analysis_results(results_blob)
                db.save_analysis_to_cache(results_blob)
                
                response_data = {
                    **results_blob,
                    'execution_time': execution_time,
                    'source': 'blob_storage'
                }
                return json_response(response_data, req=req)
            except FileNotFoundError:
                pass  # No pre-computed results yet
            
            # STEP 4: No cache available - return error (should not happen if blob trigger works)
            return json_response({
                'error': 'Analysis results not available. Please wait for data processing.',
                'execution_time': int((time.time() - start_time) * 1000)
            }, status_code=503, req=req)
            
        except Exception as e:
            logging.error(f'Error in analyze_diets: {e}')
            return json_response({
                'error': str(e),
                'execution_time': int((time.time() - start_time) * 1000)
            }, status_code=500, req=req)