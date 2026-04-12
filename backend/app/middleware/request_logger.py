"""
Request logging middleware
"""
import time
from flask import request, g
from app.utils.logger import get_logger

logger = get_logger(__name__)

class RequestLogger:
    """Request logging middleware"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize with Flask app"""
        app.before_request(self.before_request)
        app.after_request(self.after_request)
        app.teardown_request(self.teardown_request)
    
    def before_request(self):
        """Log before request"""
        g.start_time = time.time()
        
        # Log request
        logger.info(
            f"Request: {request.method} {request.path}",
            extra={
                'method': request.method,
                'path': request.path,
                'ip': request.remote_addr,
                'user_agent': request.headers.get('User-Agent')
            }
        )
    
    def after_request(self, response):
        """Log after request"""
        if hasattr(g, 'start_time'):
            duration = (time.time() - g.start_time) * 1000  # ms
            
            logger.info(
                f"Response: {request.method} {request.path} - {response.status_code} ({duration:.2f}ms)",
                extra={
                    'method': request.method,
                    'path': request.path,
                    'status': response.status_code,
                    'duration_ms': duration
                }
            )
        
        return response
    
    def teardown_request(self, exception=None):
        """Log on teardown"""
        if exception:
            logger.error(
                f"Request failed: {request.method} {request.path} - {str(exception)}",
                exc_info=exception
            )