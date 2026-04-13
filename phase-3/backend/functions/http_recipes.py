# phase-3/backend/functions/http_recipes.py

import logging
import azure.functions as func
from utils.middleware import json_response, handle_cors_preflight
from utils.blob_storage import download_csv_from_blob
from utils.data_processor import clean_and_process_data, search_recipes
from utils.auth_utils import require_auth

def register_recipes_function(app: func.FunctionApp):
    """Register recipes search/filter HTTP function"""

    @app.route(route="recipes", methods=["GET", "OPTIONS"])
    def get_recipes(req: func.HttpRequest) -> func.HttpResponse:
        """
        Search and filter recipes with pagination.

        Query params:
          - q: keyword search string
          - diet_type: filter by diet (e.g. "Keto", "Vegan")
          - page: page number (default 1)
          - per_page: results per page (default 10)
        """
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)
        
        # Authentication check for GET and POST requests, with error handling
        auth_error = require_auth(req)
        if auth_error:
            return auth_error
        
        try:
            # Read query params from the URL
            # e.g. GET /api/recipes?q=chicken&diet_type=Keto&page=2
            query = req.params.get('q', '').strip() or None
            diet_type = req.params.get('diet_type', 'all').strip()
            page = int(req.params.get('page', 1))
            per_page = int(req.params.get('per_page', 10))

            # Clamp per_page to avoid abuse (no one needs 1000 results per page)
            per_page = min(per_page, 50)
            page = max(page, 1)  # page cannot be less than 1

            # Load the cleaned CSV from blob
            # This is the pre-cleaned file saved by the blob trigger
            try:
                csv_content = download_csv_from_blob('All_Diets_Cleaned.csv')
            except FileNotFoundError:
                # Cleaned file doesn't exist yet — try the original
                csv_content = download_csv_from_blob('All_Diets.csv')

            # Use the shared cleaning step so cards get normalized fields
            # like calories and cuisine even when the raw CSV shape changes.
            processed = clean_and_process_data(csv_content)
            df = processed['cleaned_df']

            # Delegate filtering + pagination to the shared utility
            # search_recipes() is already implemented in data_processor.py
            result = search_recipes(
                df,
                query=query,
                diet_type=diet_type,
                page=page,
                per_page=per_page
            )

            return json_response(result, req=req)

        except Exception as e:
            logging.error(f'Error in get_recipes: {e}')
            return json_response({'error': str(e)}, status_code=500, req=req)
