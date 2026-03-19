# Register this blueprint by adding the following line of code 
# to your entry point file.  
# app.register_functions(dietfunction) 
# 
# Please refer to https://aka.ms/azure-functions-python-blueprints


import azure.functions as func
import logging
import os
import pandas as pd
from azure.storage.blob import BlobServiceClient

dietfunction = func.Blueprint()

@dietfunction.route(route="getDiets", auth_level=func.AuthLevel.ANONYMOUS)
def getDiets(req: func.HttpRequest) -> func.HttpResponse:

    try:
        connection_string = os.environ["STORAGE_CONNECTION_STRING"]
        container_name = os.environ["BLOB_CONTAINER_NAME"]
        file_name = os.environ["DATA_FILE_NAME"]

        blob_service = BlobServiceClient.from_connection_string(connection_string)
        blob_client = blob_service.get_blob_client(container=container_name, blob=file_name)

        stream = blob_client.download_blob()
        df = pd.read_csv(stream)

        return func.HttpResponse(
            df.to_json(orient="records"),
            mimetype="application/json",
            status_code=200
        )

    except Exception as e:
        logging.error(str(e))
        return func.HttpResponse(str(e), status_code=500)