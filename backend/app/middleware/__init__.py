"""
Middleware initialization
"""
from app.middleware.auth_middleware import AuthMiddleware
from app.middleware.error_handler import register_error_handlers, ErrorHandler
from app.middleware.request_logger import RequestLogger
from app.middleware.rate_limiter import RateLimiterMiddleware
from app.middleware.cors_middleware import CORS
from app.middleware.audit_middleware import AuditMiddleware

__all__ = [
    'AuthMiddleware',
    'register_error_handlers',
    'ErrorHandler',
    'RequestLogger',
    'RateLimiterMiddleware',
    'CORS',
    'AuditMiddleware'
]