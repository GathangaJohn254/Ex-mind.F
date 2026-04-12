"""
Cache Utilities
"""
from functools import wraps
from flask import current_app
import json
import hashlib

class Cache:
    """Simple cache wrapper"""

    def __init__(self):
        self.redis_client = None
        self._init_redis()

    def _init_redis(self):
        """Initialize Redis client"""
        try:
            from redis import Redis
            self.redis_client = Redis.from_url(
                current_app.config.get('REDIS_URL', 'redis://localhost:6379/0'),
                decode_responses=True
            )
            self.redis_client.ping()
        except Exception:
            self.redis_client = None

    def get(self, key: str):
        """Get value from cache"""
        if not self.redis_client:
            return None
        try:
            value = self.redis_client.get(key)
            return json.loads(value) if value else None
        except Exception:
            return None

    def set(self, key: str, value, expire: int = 300):
        """Set value in cache"""
        if not self.redis_client:
            return
        try:
            self.redis_client.setex(key, expire, json.dumps(value))
        except Exception:
            pass

    def delete(self, key: str):
        """Delete key from cache"""
        if not self.redis_client:
            return
        try:
            self.redis_client.delete(key)
        except Exception:
            pass

    def clear_pattern(self, pattern: str):
        """Clear keys matching pattern"""
        if not self.redis_client:
            return
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                self.redis_client.delete(*keys)
        except Exception:
            pass

    def memoize(self, expire: int = 300, key_prefix: str = None):
        """Memoization decorator"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                if not self.redis_client:
                    return f(*args, **kwargs)
                
                # Generate cache key
                cache_key = f"{key_prefix or f.__name__}:{hashlib.md5(str(args).encode() + str(kwargs).encode()).hexdigest()}"
                
                # Try to get from cache
                cached = self.get(cache_key)
                if cached is not None:
                    return cached
                
                # Execute function
                result = f(*args, **kwargs)
                
                # Store in cache
                self.set(cache_key, result, expire)
                
                return result
            return decorated_function
        return decorator

cache = Cache()