import azure.functions as func
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Startup Configuration Validation ---
# Validate required environment variables at startup.
# If any are missing, the app fails immediately with a clear error in logs
# rather than failing silently at runtime with confusing errors.
_REQUIRED_ENV_VARS = [
    'JWT_SECRET',           # Signs/verifies all tokens — no fallback allowed
    'ALLOWED_ORIGINS',      # Controls CORS — must be explicit in production
    'COSMOS_ENDPOINT',      # Database — required for user auth
    'COSMOS_KEY',
    'STORAGE_CONNECTION_STRING',  # Blob storage — required for data access
]

_missing = [var for var in _REQUIRED_ENV_VARS if not os.environ.get(var)]
if _missing:
    # This raises at import time, which Azure Functions surfaces as a startup failure.
    # You'll see this in: Azure Portal > Function App > Functions > Monitor
    raise EnvironmentError(
        f"Missing required environment variables: {', '.join(_missing)}. "
        f"Set them in Azure App Settings (Configuration > Application Settings)."
    )


# Import all function modules
from functions.http_analyze import register_analyze_function
from functions.http_auth import register_auth_functions
from functions.http_recipes import register_recipes_function
from functions.blob_trigger_cleaner import register_blob_trigger
from functions.http_health import register_health_function

# Initialize Function App
app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# Register all functions
register_analyze_function(app)
register_auth_functions(app)
register_recipes_function(app)
register_blob_trigger(app)
register_health_function(app)

logging.info("Phase 3 Diet Dashboard Functions initialized")