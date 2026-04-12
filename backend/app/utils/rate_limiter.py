"""
Rate Limiter - Rate limiting utilities
"""
import time
from functools import wraps
from typing import Dict, Tuple, Optional
from flask import request, jsonify, current_app
from redis import Redis

from app.utils.logger import get_logger
from app.constants.error_codes import ErrorCodes

logger = get_logger(__name__)

class RateLimiter:
    """Rate limiter using Redis"""

    def __init__(self):
        self.redis_client = None
        self.default_limits = {
            'default': {'limit': 100, 'window': 60},      # 100 per minute
            'auth': {'limit': 10, 'window': 300},         # 10 per 5 minutes
            'crisis': {'limit': 30, 'window': 60},        # 30 per minute
            'donation': {'limit': 20, 'window': 60},      # 20 per minute
            'chat': {'limit': 100, 'window': 60},         # 100 per minute
            'api': {'limit': 200, 'window': 60},          # 200 per minute
            'admin': {'limit': 500, 'window': 60}         # 500 per minute
        }
        self._init_redis()

    def _init_redis(self):
        """Initialize Redis client"""
        try:
            redis_url = current_app.config.get('REDIS_URL', 'redis://localhost:6379/0')
            self.redis_client = Redis.from_url(redis_url, decode_responses=True)
            self.redis_client.ping()
            logger.info("Rate limiter connected to Redis")
        except Exception as e:
            logger.warning(f"Redis connection failed: {str(e)}. Rate limiting disabled.")
            self.redis_client = None

    def get_key(self, client_id: str, endpoint: str) -> str:
        """Generate rate limit key"""
        return f"rate_limit:{endpoint}:{client_id}"

    def get_client_id(self) -> str:
        """Get client identifier (user ID or IP)"""
        # Try to get user ID from request
        if hasattr(request, 'user_id') and request.user_id:
            return f"user:{request.user_id}"
        # Fallback to IP address
        return f"ip:{request.remote_addr}"

    def get_route_limits(self, endpoint: str) -> Tuple[int, int]:
        """Get rate limits for route"""
        # Check if it's auth route
        if '/auth/' in endpoint or endpoint == 'auth':
            return self.default_limits['auth']['limit'], self.default_limits['auth']['window']
        # Check if it's crisis route
        if '/crisis/' in endpoint or 'crisis' in endpoint:
            return self.default_limits['crisis']['limit'], self.default_limits['crisis']['window']
        # Check if it's donation route
        if '/donation/' in endpoint or 'donation' in endpoint:
            return self.default_limits['donation']['limit'], self.default_limits['donation']['window']
        # Check if it's chat route
        if '/chat/' in endpoint or 'chat' in endpoint:
            return self.default_limits['chat']['limit'], self.default_limits['chat']['window']
        # Check if it's admin route
        if '/admin/' in endpoint:
            return self.default_limits['admin']['limit'], self.default_limits['admin']['window']
        # Check if it's API route
        if '/api/' in endpoint:
            return self.default_limits['api']['limit'], self.default_limits['api']['window']
        
        return self.default_limits['default']['limit'], self.default_limits['default']['window']

    def is_rate_limited(self, client_id: str, endpoint: str) -> Tuple[bool, int]:
        """Check if client is rate limited"""
        if not self.redis_client:
            return False, 0

        limit, window = self.get_route_limits(endpoint)
        key = self.get_key(client_id, endpoint)
        now = time.time()
        window_start = now - window

        # Get current window counts
        current = self.redis_client.zcount(key, window_start, now)
        
        if current >= limit:
            # Get earliest request timestamp
            oldest = self.redis_client.zrange(key, 0, 0, withscores=True)
            if oldest:
                retry_after = int(oldest[0][1] + window - now)
                return True, max(1, retry_after)
            return True, window

        return False, 0

    def record_request(self, client_id: str, endpoint: str) -> None:
        """Record a request for rate limiting"""
        if not self.redis_client:
            return

        _, window = self.get_route_limits(endpoint)
        key = self.get_key(client_id, endpoint)
        now = time.time()
        window_start = now - window

        # Add current request
        self.redis_client.zadd(key, {str(now): now})
        # Remove old entries
        self.redis_client.zremrangebyscore(key, 0, window_start)
        # Set expiry
        self.redis_client.expire(key, window)

    def limit(self, endpoint: str = None):
        """Decorator for rate limiting"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                if not self.redis_client:
                    return f(*args, **kwargs)

                client_id = self.get_client_id()
                route_endpoint = endpoint or request.endpoint or 'default'

                is_limited, retry_after = self.is_rate_limited(client_id, route_endpoint)
                
                if is_limited:
                    return jsonify({
                        'success': False,
                        'error': ErrorCodes.RATE_LIMIT_EXCEEDED,
                        'message': f'Rate limit exceeded. Try again in {retry_after} seconds.',
                        'retry_after': retry_after
                    }), 429

                # Record the request
                self.record_request(client_id, route_endpoint)
                
                return f(*args, **kwargs)
            return decorated_function
        return decorator

    def get_remaining(self, client_id: str, endpoint: str) -> int:
        """Get remaining requests allowed"""
        if not self.redis_client:
            return 100

        limit, window = self.get_route_limits(endpoint)
        key = self.get_key(client_id, endpoint)
        now = time.time()
        window_start = now - window

        current = self.redis_client.zcount(key, window_start, now)
        return max(0, limit - current)

    def get_reset_time(self, client_id: str, endpoint: str) -> int:
        """Get time until rate limit resets"""
        if not self.redis_client:
            return 0

        _, window = self.get_route_limits(endpoint)
        key = self.get_key(client_id, endpoint)
        now = time.time()

        # Get earliest request in current window
        oldest = self.redis_client.zrange(key, 0, 0, withscores=True)
        if oldest:
            reset_time = int(oldest[0][1] + window - now)
            return max(0, reset_time)
        
        return 0

    def reset(self, client_id: str, endpoint: str) -> None:
        """Reset rate limit for client"""
        if not self.redis_client:
            return

        key = self.get_key(client_id, endpoint)
        self.redis_client.delete(key)

    def clear_all(self) -> int:
        """Clear all rate limit keys"""
        if not self.redis_client:
            return 0

        keys = self.redis_client.keys("rate_limit:*")
        if keys:
            return self.redis_client.delete(*keys)
        return 0

# Global instance
rate_limiter = RateLimiter()