import os
import json
import logging
from azure.storage.blob import BlobServiceClient, ContentSettings


def get_blob_service_client():
    """Get BlobServiceClient using connection string from environment"""
    connection_string = os.environ.get('STORAGE_CONNECTION_STRING')
    if not connection_string:
        raise ValueError('STORAGE_CONNECTION_STRING not set')
    return BlobServiceClient.from_connection_string(connection_string)


def download_csv_from_blob(blob_name=None):
    """Download CSV content from Azure Blob Storage"""
    blob_service_client = get_blob_service_client()
    container_name = os.environ.get('BLOB_CONTAINER_NAME', 'dietdata')
    blob_name = blob_name or os.environ.get('BLOB_NAME', 'All_Diets.csv')
    
    logging.info(f'Downloading blob: {container_name}/{blob_name}')
    
    blob_client = blob_service_client.get_blob_client(
        container=container_name, 
        blob=blob_name
    )
    
    if not blob_client.exists():
        raise FileNotFoundError(f'Blob {blob_name} not found')
    
    content = blob_client.download_blob().readall().decode('utf-8')
    logging.info(f'Downloaded {len(content)} characters from {blob_name}')
    return content


def upload_csv_to_blob(csv_content, blob_name):
    """Upload CSV content to Azure Blob Storage"""
    blob_service_client = get_blob_service_client()
    container_name = os.environ.get('BLOB_CONTAINER_NAME', 'dietdata')
    
    blob_client = blob_service_client.get_blob_client(
        container=container_name,
        blob=blob_name
    )
    
    blob_client.upload_blob(
        csv_content, 
        overwrite=True,
        content_settings=ContentSettings(content_type='text/csv')
    )
    logging.info(f'Uploaded {len(csv_content)} characters to {blob_name}')


# blob_storage.py — replace lines 55-58

def download_json_from_blob(blob_name):
    """Download and parse JSON from blob storage.
    
    Unlike download_csv_from_blob, this does NOT fall back to BLOB_NAME env var
    because JSON blobs are always referenced explicitly by name.
    """
    blob_service_client = get_blob_service_client()
    container_name = os.environ.get('BLOB_CONTAINER_NAME', 'dietdata')
    
    logging.info(f'Downloading blob: {container_name}/{blob_name}')
    
    blob_client = blob_service_client.get_blob_client(
        container=container_name,
        blob=blob_name
    )
    
    if not blob_client.exists():
        raise FileNotFoundError(f'Blob {blob_name} not found')
    
    content = blob_client.download_blob().readall().decode('utf-8')
    return json.loads(content)


def upload_json_to_blob(data, blob_name):
    """Upload JSON data to blob"""
    json_content = json.dumps(data, indent=2)
    blob_service_client = get_blob_service_client()
    container_name = os.environ.get('BLOB_CONTAINER_NAME', 'dietdata')
    
    blob_client = blob_service_client.get_blob_client(
        container=container_name,
        blob=blob_name
    )
    
    blob_client.upload_blob(
        json_content,
        overwrite=True,
        content_settings=ContentSettings(content_type='application/json')
    )
    logging.info(f'Uploaded JSON to {blob_name}')


def get_blob_last_modified(blob_name):
    """Get last modified timestamp of blob"""
    try:
        blob_service_client = get_blob_service_client()
        container_name = os.environ.get('BLOB_CONTAINER_NAME', 'dietdata')
        blob_client = blob_service_client.get_blob_client(
            container=container_name,
            blob=blob_name
        )
        props = blob_client.get_blob_properties()
        return props.last_modified
    except Exception as e:
        logging.warning(f'Could not get last modified for {blob_name}: {e}')
        return None