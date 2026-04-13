import azure.functions as func
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import all function modules
from functions.http_analyze import register_analyze_function
from functions.http_auth import register_auth_functions
from functions.http_clusters import register_clusters_function
from functions.http_recipes import register_recipes_function
from functions.blob_trigger_cleaner import register_blob_trigger
from functions.http_health import register_health_function

# Initialize Function App
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# Register all functions
register_analyze_function(app)
register_auth_functions(app)
register_clusters_function(app)
register_recipes_function(app)
register_blob_trigger(app)
register_health_function(app)

logging.info("Phase 3 Diet Dashboard Functions initialized")
