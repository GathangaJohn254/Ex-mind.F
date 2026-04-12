"""
Rate Limiter Middleware
"""
import time
from functools import wraps
from flask import request, jsonify, current_app
from redis import Redis
from app.utils.logger import get_logger
from app.constants.error_codes import ErrorCodes

logger = get_logger(__name__)

class RateLimiterMiddleware:
    """Rate limiting middleware using Redis"""

    def __init__(self, app=None):
        self.redis_client = None
        self.default_limits = {
            'default': {'limit': 100, 'window': 60},  # 100 per minute
            'auth': {'limit': 10, 'window': 300},     # 10 per 5 minutes
            'api': {'limit': 200, 'window': 60},      # 200 per minute
            'crisis': {'limit': 30, 'window': 60},    # 30 per minute
            'donation': {'limit': 20, 'window': 60},  # 20 per minute
            'chat': {'limit': 100, 'window': 60}      # 100 per minute
        }
        if app:
            self.init_app(app)

    def init_app(self, app):
        """Initialize with Flask app"""
        try:
            redis_url = app.config.get('REDIS_URL', 'redis://localhost:6379/0')
            self.redis_client = Redis.from_url(redis_url, decode_responses=True)
            # Test connection
            self.redis_client.ping()
            logger.info("Rate limiter connected to Redis")
        except Exception as e:
            logger.warning(f"Redis connection failed: {str(e)}. Rate limiting disabled.")
            self.redis_client = None

    def get_rate_limit_key(self, client_id: str, endpoint: str) -> str:
        """Generate rate limit key"""
        return f"rate_limit:{endpoint}:{client_id}"

    def is_rate_limited(self, client_id: str, endpoint: str, limit: int, window: int) -> tuple:
        """Check if client is rate limited"""
        if not self.redis_client:
            return False, 0

        key = self.get_rate_limit_key(client_id, endpoint)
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

    def record_request(self, client_id: str, endpoint: str, window: int):
        """Record a request for rate limiting"""
        if not self.redis_client:
            return

        key = self.get_rate_limit_key(client_id, endpoint)
        now = time.time()
        window_start = now - window

        # Add current request
        self.redis_client.zadd(key, {str(now): now})
        # Remove old entries
        self.redis_client.zremrangebyscore(key, 0, window_start)
        # Set expiry
        self.redis_client.expire(key, window)

    def get_client_id(self) -> str:
        """Get client identifier (IP or user ID)"""
        # Try to get user ID from request
        if hasattr(request, 'user_id') and request.user_id:
            return f"user:{request.user_id}"
        # Fallback to IP address
        return f"ip:{request.remote_addr}"

    def get_route_limit(self, endpoint: str) -> tuple:
        """Get rate limit for route"""
        # Check if it's auth route
        if '/auth/' in endpoint or endpoint == 'auth':
            return self.default_limits['auth']
        # Check if it's crisis route
        if '/crisis/' in endpoint or 'crisis' in endpoint:
            return self.default_limits['crisis']
        # Check if it's donation route
        if '/donation/' in endpoint or 'donation' in endpoint:
            return self.default_limits['donation']
        # Check if it's chat route
        if '/chat/' in endpoint or 'chat' in endpoint:
            return self.default_limits['chat']
        # Check if it's API route
        if '/api/' in endpoint:
            return self.default_limits['api']
        
        return self.default_limits['default']

    def limit(self, endpoint: str = None):
        """Decorator for rate limiting"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                if not self.redis_client:
                    return f(*args, **kwargs)

                client_id = self.get_client_id()
                route_endpoint = endpoint or request.endpoint or 'default'
                limit, window = self.get_route_limit(route_endpoint)

                is_limited, retry_after = self.is_rate_limited(client_id, route_endpoint, limit, window)
                
                if is_limited:
                    return jsonify({
                        'success': False,
                        'error': ErrorCodes.RATE_LIMIT_EXCEEDED,
                        'message': f'Rate limit exceeded. Try again in {retry_after} seconds.',
                        'retry_after': retry_after
                    }), 429

                # Record the request
                self.record_request(client_id, route_endpoint, window)
                
                return f(*args, **kwargs)
            return decorated_function
        return decorator

# Global instance
rate_limiter = RateLimiterMiddleware()