import os
import json
import logging
import pickle
from typing import Optional


class CacheManager:
    """Redis cache manager for analysis results"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._redis = None
        return cls._instance
    
    def _get_redis(self):
        """Lazy initialization of Redis connection"""
        if self._redis is None:
            try:
                import redis
                self._redis = redis.Redis(
                    host=os.environ.get('REDIS_HOST', 'localhost'),
                    port=int(os.environ.get('REDIS_PORT', 6379)),
                    password=os.environ.get('REDIS_PASSWORD'),
                    ssl=os.environ.get('REDIS_SSL', 'false').lower() == 'true',
                    decode_responses=True
                )
                # Test connection
                self._redis.ping()
                logging.info('Redis connection established')
            except Exception as e:
                logging.warning(f'Redis not available, using in-memory fallback: {e}')
                self._redis = None
        return self._redis
    
    def get(self, key: str) -> Optional[dict]:
        """Get value from cache"""
        try:
            r = self._get_redis()
            if r:
                data = r.get(key)
                if data:
                    return json.loads(data)
            return None
        except Exception as e:
            logging.warning(f'Cache get error: {e}')
            return None
    
    def set(self, key: str, value: dict, expire_seconds: int = 3600):
        """Set value in cache with expiration"""
        try:
            r = self._get_redis()
            if r:
                r.setex(key, expire_seconds, json.dumps(value))
                logging.info(f'Cached {key} for {expire_seconds}s')
        except Exception as e:
            logging.warning(f'Cache set error: {e}')
    
    def delete(self, key: str):
        """Delete key from cache"""
        try:
            r = self._get_redis()
            if r:
                r.delete(key)
        except Exception as e:
            logging.warning(f'Cache delete error: {e}')
    
    def get_analysis_results(self):
        """Get cached analysis results"""
        return self.get('analysis_results')
    
    def set_analysis_results(self, results: dict):
        """Cache analysis results (long expiration since only changes when file changes)"""
        self.set('analysis_results', results, expire_seconds=86400)  # 24 hours
    
    def invalidate_analysis(self):
        """Invalidate analysis cache"""
        self.delete('analysis_results')
        logging.info('Analysis cache invalidated')


# Global cache instance
cache = CacheManager()