# functions/http_health.py
#
# Health check endpoint — /api/health
# No auth required. Publicly accessible by design.
# Returns 200 if all critical dependencies are reachable.
# Returns 503 if any critical dependency is down.

import logging
import time
import os
from datetime import datetime, timezone

import azure.functions as func
from utils.middleware import json_response, handle_cors_preflight


# ─── Individual component checks ──────────────────────────────────────────────
#
# Each check is a standalone function. Why not one big try/except?
# Because one failure must not mask the others. If Redis is down AND
# Cosmos is slow, you need to see both — not just the first failure.


def _check_redis() -> dict:
    """
    Ping Redis with a fresh connection and a hard timeout.

    Why a fresh connection instead of reusing the cache singleton?
    The singleton's connection object might be alive (not None) but the
    underlying TCP socket could be dead — Azure Cache for Redis drops idle
    connections after a period. A fresh ping proves the network path, not
    just that the Python object was initialized.

    Why socket_connect_timeout=3?
    Health checks must respond fast. If Redis takes >3s to accept a
    connection, something is wrong. Fail quickly and report it.
    """
    start = time.time()
    try:
        import redis as redis_lib

        host = os.environ.get('REDIS_HOST')
        password = os.environ.get('REDIS_PASSWORD')

        if not host or not password:
            # Missing config is an environment problem, not a Redis problem.
            # Report it clearly so you know what to fix.
            return {
                'status': 'unhealthy',
                'error': 'Redis not configured',
            }

        r = redis_lib.Redis(
            host=host,
            port=int(os.environ.get('REDIS_PORT', 6380)),
            password=password,
            ssl=os.environ.get('REDIS_SSL', 'false').lower() == 'true',
            socket_connect_timeout=3,   # fail fast on network issue
            socket_timeout=3,           # fail fast on slow response
            decode_responses=True,
        )
        r.ping()   # raises redis.ConnectionError if unreachable

        return {
            'status': 'healthy',
            'latency_ms': int((time.time() - start) * 1000),
        }
    except Exception as e:
        logging.warning(f'[health] Redis check failed: {e}')
        return {
            'status': 'unhealthy',
            'error': 'Redis ping failed',   # don't echo e — it may contain host/port
            'latency_ms': int((time.time() - start) * 1000),
        }


def _check_cosmos() -> dict:
    """
    Verify Cosmos DB connectivity by listing databases.

    Why list_databases() instead of a read_item()?
    list_databases() is the lightest authenticated call — it proves:
      1. The endpoint is reachable (network)
      2. The key is valid (auth)
    It doesn't require knowing a specific database or container name.
    A read_item() would require a known ID, making the check fragile.

    Why a fresh CosmosClient instead of the db singleton?
    Same reason as Redis — we want to verify the live network path,
    not just that the Python singleton object exists.
    """
    start = time.time()
    try:
        from azure.cosmos import CosmosClient

        endpoint = os.environ.get('COSMOS_ENDPOINT')
        key = os.environ.get('COSMOS_KEY')

        if not endpoint or not key:
            return {
                'status': 'unhealthy',
                'error': 'Cosmos DB not configured',
            }

        client = CosmosClient(endpoint, credential=key)

        # list() forces the iterator to execute — without it, the SDK
        # returns a lazy generator and makes no network call.
        list(client.list_databases())

        return {
            'status': 'healthy',
            'latency_ms': int((time.time() - start) * 1000),
        }
    except Exception as e:
        logging.warning(f'[health] Cosmos check failed: {e}')
        return {
            'status': 'unhealthy',
            'error': 'Cosmos DB unreachable',
            'latency_ms': int((time.time() - start) * 1000),
        }


def _check_blob() -> dict:
    """
    Verify Blob Storage by checking if the data container exists.

    Why container.exists() instead of listing blobs?
    exists() is a single HEAD request — O(1), no data transferred.
    Listing blobs could return thousands of entries and hit SDK pagination.

    Why check the container and not a specific blob?
    Blobs come and go (All_Diets.csv gets replaced). The container
    is permanent infrastructure — if it's missing, something is very wrong.
    """
    start = time.time()
    try:
        from azure.storage.blob import BlobServiceClient

        connection_string = os.environ.get('STORAGE_CONNECTION_STRING')
        if not connection_string:
            return {
                'status': 'unhealthy',
                'error': 'Blob Storage not configured',
            }

        client = BlobServiceClient.from_connection_string(connection_string)
        container_name = os.environ.get('BLOB_CONTAINER_NAME', 'diet-data')
        container_client = client.get_container_client(container_name)

        if not container_client.exists():
            # Container missing is a DEGRADED state — auth and network are fine,
            # but the data layer isn't set up. Your app will fail when it tries
            # to read data, but auth and metadata calls still work.
            return {
                'status': 'degraded',
                'error': f'Container not found',
                'latency_ms': int((time.time() - start) * 1000),
            }

        return {
            'status': 'healthy',
            'latency_ms': int((time.time() - start) * 1000),
        }
    except Exception as e:
        logging.warning(f'[health] Blob Storage check failed: {e}')
        return {
            'status': 'unhealthy',
            'error': 'Blob Storage unreachable',
            'latency_ms': int((time.time() - start) * 1000),
        }


def _check_environment() -> dict:
    """
    Verify all required environment variables are present.

    Why check this in the health endpoint and not just at startup?
    Startup validation (in function_app.py) catches missing vars when
    the app boots. But Azure Functions can hot-reload config without
    restarting the process — a var could be deleted after startup.
    The health check catches that drift.

    Why NOT list the missing var names in the response?
    Configuration key names are internal information. Leaking them to
    anyone who can reach /api/health makes reconnaissance easier for
    an attacker. Log the detail server-side, return only the count.
    """
    required = [
        'JWT_SECRET',
        'ALLOWED_ORIGINS',
        'COSMOS_ENDPOINT',
        'COSMOS_KEY',
        'STORAGE_CONNECTION_STRING',
        'REDIS_HOST',
        'REDIS_PASSWORD',
    ]
    missing = [v for v in required if not os.environ.get(v)]

    if missing:
        # Log the names server-side (visible in Azure Monitor) but don't
        # send them to the caller.
        logging.error(f'[health] Missing environment variables: {missing}')
        return {
            'status': 'unhealthy',
            'error': f'{len(missing)} required variable(s) not configured',
        }

    return {'status': 'healthy'}


# ─── Overall status logic ─────────────────────────────────────────────────────
#
# Not all dependencies are equally critical. Redis failing is bad but
# your app degrades gracefully — it falls back to Cosmos. Cosmos failing
# means no user auth AND no cache fallback. That's critical (unhealthy).
#
# The three-tier status model:
#   healthy   — everything is working
#   degraded  — non-critical dependency down, app still serves requests
#   unhealthy — critical dependency down, app cannot serve correctly

def _overall_status(checks: dict) -> tuple[str, int]:
    """
    Derive the overall status and HTTP code from individual check results.

    Returns (status_string, http_status_code).

    Why 503 for unhealthy instead of 200?
    Azure's load balancer reads status codes, not JSON bodies. A 503
    tells it to stop routing traffic to this instance immediately.
    A 200 with {"status": "unhealthy"} would keep sending users to a
    broken instance.

    Why 200 for degraded?
    The app is still serving requests (Redis down → Cosmos fallback active).
    Returning 503 would make the load balancer pull this instance from
    rotation unnecessarily.
    """
    statuses = {c['status'] for c in checks.values()}

    if 'unhealthy' in statuses:
        return 'unhealthy', 503
    if 'degraded' in statuses:
        return 'degraded', 200
    return 'healthy', 200


# ─── Route registration ───────────────────────────────────────────────────────

def register_health_function(app: func.FunctionApp):
    """Register the /api/health endpoint."""

    @app.route(route="health", methods=["GET", "OPTIONS"])
    def health_check(req: func.HttpRequest) -> func.HttpResponse:

        # CORS preflight — same pattern as your other routes.
        # Health checks are called by browsers (your monitoring dashboard)
        # and by Azure infrastructure. Both need OPTIONS to work.
        if req.method == 'OPTIONS':
            return handle_cors_preflight(req=req)

        # No require_auth here — intentionally public.
        # Reason: Azure's health probes, uptime monitors (Pingdom, etc.),
        # and your own monitoring dashboard all call this without tokens.
        # The endpoint reveals no sensitive data — only connectivity status.

        request_start = time.time()
        logging.info('[health] Health check requested')

        # Run all checks. Even if one raises an unexpected exception,
        # the others still complete — each check is fully isolated.
        checks = {
            'environment': _check_environment(),
            'redis':       _check_redis(),
            'cosmos_db':   _check_cosmos(),
            'blob_storage': _check_blob(),
        }

        status, http_code = _overall_status(checks)

        body = {
            'status': status,
            # ISO 8601 with UTC timezone — unambiguous across timezones.
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'total_latency_ms': int((time.time() - request_start) * 1000),
            'checks': checks,
        }

        logging.info(f'[health] Result: {status} in {body["total_latency_ms"]}ms')

        return json_response(body, status_code=http_code, req=req)
