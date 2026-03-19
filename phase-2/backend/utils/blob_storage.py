# utils/blob_storage.py

import os
from azure.storage.blob import BlobServiceClient


def download_csv_from_blob():
    """
    Downloads a CSV file from Azure Blob Storage and returns its content as a string.

    This function reads environment variables:
    - STORAGE_CONNECTION_STRING
    - BLOB_CONTAINER_NAME
    - DATA_FILE_NAME

    Returns:
        str: CSV file content
    """

    # 1. Read environment variables
    connection_string = os.environ.get("STORAGE_CONNECTION_STRING")
    container_name = os.environ.get("BLOB_CONTAINER_NAME")
    blob_name = os.environ.get("DATA_FILE_NAME")

    # Basic validation (fail early if misconfigured)
    if not connection_string:
        raise Exception("Missing STORAGE_CONNECTION_STRING")

    if not container_name:
        raise Exception("Missing BLOB_CONTAINER_NAME")

    if not blob_name:
        raise Exception("Missing DATA_FILE_NAME")
    
    # debugging
    print("DATA_FILE_NAME:", os.environ.get("DATA_FILE_NAME")) 

    # 2. Create Blob Service Client
    blob_service_client = BlobServiceClient.from_connection_string(connection_string)

    # 3. Get container client
    container_client = blob_service_client.get_container_client(container_name)

    # 4. Get blob client
    blob_client = container_client.get_blob_client(blob_name)

    # 5. Download blob content
    downloader = blob_client.download_blob()

    # 6. Convert bytes → string (CSV is text)
    csv_content = downloader.readall().decode("utf-8")

    return csv_content