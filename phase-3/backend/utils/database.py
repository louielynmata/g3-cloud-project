import os
import logging
from azure.cosmos import CosmosClient, PartitionKey
from azure.cosmos.exceptions import CosmosHttpResponseError


class CosmosDBManager:
    """Cosmos DB manager for user data and cache"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._client = None
            cls._instance._database = None
        return cls._instance
    
    def _get_client(self):
        """Lazy initialization of Cosmos client"""
        if self._client is None:
            endpoint = os.environ.get('COSMOS_ENDPOINT')
            key = os.environ.get('COSMOS_KEY')
            
            if not endpoint or not key:
                logging.warning('Cosmos DB not configured')
                return None
            
            self._client = CosmosClient(endpoint, credential=key)
            database_name = os.environ.get('COSMOS_DATABASE', 'diet-dashboard')
            # create_database_if_not_exists() is the correct call here.
            # get_database_client() only creates a local Python object — it doesn't verify or create anything on Azure. If the database doesn't exist, every downstream call (like create_container_if_not_exists) will throw a Cosmos DB 404 "Resource Not Found".
            self._database = self._client.create_database_if_not_exists(id=database_name)
            logging.info('Cosmos DB connection established')
        
        return self._database
    
    def get_user_container(self):
        """Get or create users container"""
        db = self._get_client()
        if not db:
            return None
        
        container_name = os.environ.get('COSMOS_USER_CONTAINER', 'users')
        # create_container_if_not_exists() is the correct idiomatic method.
        # It checks existence and creates atomically — safe to call every time.
        return db.create_container_if_not_exists(
            id=container_name,
            partition_key=PartitionKey(path='/email'),
            offer_throughput=400
        )
    
    def get_cache_container(self):
        """Get or create cache container"""
        db = self._get_client()
        if not db:
            return None
        
        container_name = os.environ.get('COSMOS_CACHE_CONTAINER', 'analysis-cache')
        # create_container_if_not_exists() is the correct idiomatic method.
        # It checks existence and creates atomically — safe to call every time.
        return db.create_container_if_not_exists(
            id=container_name,
            partition_key=PartitionKey(path='/cache_key'),
            offer_throughput=400
        )
    # User operations
    def get_user_by_email(self, email: str):
        """Get user by email"""
        container = self.get_user_container()
        if not container:
            return None
        
        try:
            query = "SELECT * FROM c WHERE c.email = @email"
            params = [{"name": "@email", "value": email}]
            results = list(container.query_items(query, parameters=params, enable_cross_partition_query=True))
            return results[0] if results else None
        except Exception as e:
            logging.error(f'Error getting user: {e}')
            return None
    
    def create_user(self, user_data: dict):
        """Create new user"""
        container = self.get_user_container()
        if not container:
            return None
        
        try:
            return container.create_item(body=user_data)
        except Exception as e:
            logging.error(f'Error creating user: {e}')
            raise
    
    def update_user(self, user_data: dict):
        """Update user"""
        container = self.get_user_container()
        if not container:
            return None
        
        try:
            return container.replace_item(item=user_data['id'], body=user_data)
        except Exception as e:
            logging.error(f'Error updating user: {e}')
            raise
    
    # Cache operations (fallback if Redis not available)
    def get_cached_analysis(self):
        """Get analysis from Cosmos cache"""
        container = self.get_cache_container()
        if not container:
            return None
        
        try:
            return container.read_item(item='analysis_results', partition_key='analysis')
        except CosmosHttpResponseError:
            return None
        except Exception as e:
            logging.error(f'Error reading cache: {e}')
            return None
    
    def save_analysis_to_cache(self, results: dict):
        """Save analysis to Cosmos cache"""
        container = self.get_cache_container()
        if not container:
            return None
        
        try:
            cache_item = {
                'id': 'analysis_results',
                'cache_key': 'analysis',
                'data': results,
                'ttl': 86400  # 24 hours
            }
            return container.upsert_item(body=cache_item)
        except Exception as e:
            logging.error(f'Error saving cache: {e}')


# Global database instance
db = CosmosDBManager()