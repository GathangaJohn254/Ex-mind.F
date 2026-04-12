"""
CORS Middleware
"""
from flask import request, current_app
from functools import wraps

class CORS:
    """CORS middleware for handling cross-origin requests"""

    def __init__(self, app=None):
        self.allowed_origins = []
        self.allowed_methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS']
        self.allowed_headers = ['Content-Type', 'Authorization', 'X-Requested-With', 'Accept', 'Origin']
        self.exposed_headers = ['Content-Disposition', 'X-Total-Count']
        self.max_age = 86400  # 24 hours
        self.supports_credentials = True

        if app:
            self.init_app(app)

    def init_app(self, app):
        """Initialize with Flask app"""
        # Get allowed origins from config
        self.allowed_origins = app.config.get('CORS_ORIGINS', ['http://localhost:3000', 'http://localhost:5000'])
        
        # Register after_request handler
        app.after_request(self.add_cors_headers)
        
        # Add OPTIONS handler for all routes
        app.before_request(self.handle_options)
        
        current_app.logger.info(f"CORS initialized with origins: {self.allowed_origins}")

    def add_cors_headers(self, response):
        """Add CORS headers to response"""
        origin = request.headers.get('Origin')
        
        # Check if origin is allowed
        if origin in self.allowed_origins or '*' in self.allowed_origins:
            response.headers.add('Access-Control-Allow-Origin', origin)
            response.headers.add('Access-Control-Allow-Credentials', str(self.supports_credentials).lower())
            
            # Add allowed methods and headers for preflight
            if request.method == 'OPTIONS':
                response.headers.add('Access-Control-Allow-Methods', ', '.join(self.allowed_methods))
                response.headers.add('Access-Control-Allow-Headers', ', '.join(self.allowed_headers))
                response.headers.add('Access-Control-Max-Age', str(self.max_age))
            
            # Add exposed headers
            if self.exposed_headers:
                response.headers.add('Access-Control-Expose-Headers', ', '.join(self.exposed_headers))
        
        return response

    def handle_options(self):
        """Handle OPTIONS requests for preflight"""
        if request.method == 'OPTIONS':
            # Create empty response
            response = current_app.make_default_options_response()
            # CORS headers will be added by after_request
            return response

    def add_origin(self, origin):
        """Add allowed origin"""
        if origin not in self.allowed_origins:
            self.allowed_origins.append(origin)

    def remove_origin(self, origin):
        """Remove allowed origin"""
        if origin in self.allowed_origins:
            self.allowed_origins.remove(origin)

    def allow_all_origins(self):
        """Allow all origins (development only)"""
        self.allowed_origins = ['*']

    def restrict_origins(self, origins):
        """Restrict to specific origins"""
        self.allowed_origins = origins