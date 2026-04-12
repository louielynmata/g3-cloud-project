import logging
import azure.functions as func
from utils.blob_storage import download_csv_from_blob, upload_csv_to_blob, upload_json_to_blob
from utils.data_processor import clean_and_process_data
from utils.cache_manager import cache
from utils.database import db


def register_blob_trigger(app: func.FunctionApp):
    """Register blob trigger function"""
    
    @app.blob_trigger(
        arg_name="myblob",
        path="diet-data/All_Diets.csv",
        connection="STORAGE_CONNECTION_STRING"
    )
    def process_diet_file(myblob: func.InputStream):
        """
        Triggered when All_Diets.csv is uploaded/updated.
        Performs data cleaning and pre-computes analysis results.
        """
        logging.info(f"Blob trigger fired! File: {myblob.name}, Size: {myblob.length} bytes")
        
        try:
            # Read blob content
            csv_content = myblob.read().decode('utf-8')
            logging.info(f"Read {len(csv_content)} characters from blob")
            
            # STEP 1: Data Cleaning
            logging.info("Starting data cleaning...")
            processed = clean_and_process_data(csv_content)
            
            # Save cleaned CSV
            clean_blob_name = 'All_Diets_Cleaned.csv'
            upload_csv_to_blob(processed['cleaned_csv'], clean_blob_name)
            logging.info(f"Saved cleaned data to {clean_blob_name}")
            
            # STEP 2: Pre-compute Analysis Results
            analysis_results = processed['analysis_results']
            
            # Save to blob storage (as JSON)
            upload_json_to_blob(analysis_results, 'analysis_results.json')
            logging.info("Saved analysis results to blob storage")
            
            # Save to Redis cache
            cache.set_analysis_results(analysis_results)
            logging.info("Cached results in Redis")
            
            # Save to Cosmos DB (fallback cache)
            db.save_analysis_to_cache(analysis_results)
            logging.info("Saved results to Cosmos DB cache")
            
            # Invalidate any old cache entries
            logging.info("Cache updated successfully")
            
            logging.info(
                f"Processing complete! "
                f"Rows: {processed['metadata']['original_rows']} -> {processed['metadata']['cleaned_rows']}, "
                f"Diet types: {analysis_results['labels']}"
            )
            
        except Exception as e:
            logging.error(f"Error processing blob: {e}")
            raise  # Re-raise to trigger retry logic