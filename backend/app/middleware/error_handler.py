"""
Error handling middleware
"""
from flask import jsonify, current_app
from werkzeug.exceptions import HTTPException
from werkzeug.exceptions import BadRequest, Unauthorized, Forbidden, NotFound, MethodNotAllowed
import traceback

from app.constants.error_codes import ErrorCodes
from app.utils.logger import get_logger

logger = get_logger(__name__)

class ErrorHandler:
    """Error handler class"""
    
    @staticmethod
    def handle_general_error(e):
        """Handle general exceptions"""
        logger.error(f"Unhandled exception: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': ErrorCodes.INTERNAL_ERROR,
            'message': 'An internal server error occurred'
        }), 500
    
    @staticmethod
    def handle_http_error(e):
        """Handle HTTP exceptions"""
        response = {
            'success': False,
            'error': getattr(e, 'code', 500),
            'message': e.description
        }
        
        # Map HTTP errors to our error codes
        if isinstance(e, BadRequest):
            response['error'] = ErrorCodes.MISSING_FIELD
        elif isinstance(e, Unauthorized):
            response['error'] = ErrorCodes.INVALID_CREDENTIALS
        elif isinstance(e, Forbidden):
            response['error'] = ErrorCodes.PERMISSION_DENIED
        elif isinstance(e, NotFound):
            response['error'] = ErrorCodes.NOT_FOUND
        elif isinstance(e, MethodNotAllowed):
            response['error'] = ErrorCodes.INVALID_METHOD
        
        logger.warning(f"HTTP error: {e.code} - {e.description}")
        return jsonify(response), e.code
    
    @staticmethod
    def handle_validation_error(e):
        """Handle validation errors"""
        return jsonify({
            'success': False,
            'error': ErrorCodes.VALIDATION_ERROR,
            'message': str(e),
            'errors': getattr(e, 'errors', None)
        }), 400
    
    @staticmethod
    def handle_rate_limit_error(e):
        """Handle rate limit errors"""
        return jsonify({
            'success': False,
            'error': ErrorCodes.RATE_LIMIT_EXCEEDED,
            'message': 'Too many requests. Please try again later.',
            'retry_after': getattr(e, 'retry_after', 60)
        }), 429

def register_error_handlers(app):
    """Register error handlers with Flask app"""
    app.register_error_handler(Exception, ErrorHandler.handle_general_error)
    app.register_error_handler(HTTPException, ErrorHandler.handle_http_error)
    app.register_error_handler(400, ErrorHandler.handle_validation_error)
    app.register_error_handler(429, ErrorHandler.handle_rate_limit_error)
    
    # Log registered handlers
    logger.info("Error handlers registered")