import logging

import azure.functions as func

from utils.auth_utils import require_auth
from utils.blob_storage import download_csv_from_blob
from utils.data_processor import clean_and_process_data, generate_cluster_results
from utils.middleware import handle_cors_preflight, json_response


def register_clusters_function(app: func.FunctionApp):
    """Register the clusters HTTP function."""

    @app.route(route="clusters", methods=["GET", "OPTIONS"])
    def get_clusters(req: func.HttpRequest) -> func.HttpResponse:
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)

        auth_error = require_auth(req)
        if auth_error:
            return auth_error

        try:
            try:
                csv_content = download_csv_from_blob('All_Diets_Cleaned.csv')
                processed = clean_and_process_data(csv_content)
                df = processed['cleaned_df']
            except FileNotFoundError:
                csv_content = download_csv_from_blob('All_Diets.csv')
                processed = clean_and_process_data(csv_content)
                df = processed['cleaned_df']
            cluster_results = generate_cluster_results(df)

            return json_response(cluster_results, req=req)

        except Exception as e:
            logging.error(f'Error in get_clusters: {e}')
            return json_response({'error': str(e)}, status_code=500, req=req)
