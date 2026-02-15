from azure.storage.blob import BlobServiceClient
import pandas as pd
import io
import json
import os

def process_nutritional_data_from_azurite():
    CONNECT_STR = os.getenv("AZURITE_CONNECTION_STRING")
    if not CONNECT_STR:
        raise RuntimeError("AZURITE_CONNECTION_STRING is not set")

    blob_service_client = BlobServiceClient.from_connection_string(CONNECT_STR)

    container_name = "datasets"
    blob_name = "All_Diets.csv"

    blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)

    stream = blob_client.download_blob().readall()
    df = pd.read_csv(io.BytesIO(stream))

    avg_macros = df.groupby("Diet_type")[["Protein(g)", "Carbs(g)", "Fat(g)"]].mean()
    result = avg_macros.reset_index().to_dict(orient="records")

    os.makedirs("simulated_nosql", exist_ok=True)
    with open("simulated_nosql/results.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    return "Data processed and stored successfully."

if __name__ == "__main__":
    print(process_nutritional_data_from_azurite())
