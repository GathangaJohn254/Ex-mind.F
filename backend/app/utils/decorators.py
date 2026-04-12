"""
Custom decorators
"""
import functools
from flask import jsonify, request, current_app
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from functools import wraps
import logging

from app.constants.error_codes import ErrorCodes
from app.utils.rate_limiter import rate_limiter
from app.utils.logger import get_logger

logger = get_logger(__name__)

def handle_exceptions(f):
    """Decorator to handle exceptions and return consistent error responses"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(f"Unhandled exception in {f.__name__}: {str(e)}", exc_info=True)
            return jsonify({
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'An internal error occurred. Please try again later.'
            }), 500
    return decorated_function

def rate_limit(limit=None, period=None):
    """Decorator for rate limiting"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if limit and period:
                # Get client identifier
                client_id = request.remote_addr
                if hasattr(request, 'user') and request.user:
                    client_id = str(request.user.id)
                
                # Apply rate limit
                key = f"{f.__name__}:{client_id}"
                rate_limiter.check_rate_limit(key, limit, period)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    @handle_exceptions
    def decorated_function(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        
        from app.models.user import User
        user = User.query.get(user_id)
        
        if not user or not user.is_admin:
            return jsonify({
                'success': False,
                'error': ErrorCodes.PERMISSION_DENIED,
                'message': 'Admin access required'
            }), 403
        
        return f(*args, **kwargs)
    return decorated_function

def volunteer_required(f):
    """Decorator to require volunteer role"""
    @wraps(f)
    @handle_exceptions
    def decorated_function(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        
        from app.models.user import User
        user = User.query.get(user_id)
        
        if not user or (not user.is_volunteer and not user.is_admin):
            return jsonify({
                'success': False,
                'error': ErrorCodes.PERMISSION_DENIED,
                'message': 'Volunteer access required'
            }), 403
        
        return f(*args, **kwargs)
    return decorated_function

def permission_required(permission):
    """Decorator to require specific permission"""
    def decorator(f):
        @wraps(f)
        @handle_exceptions
        def decorated_function(*args, **kwargs):
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            
            from app.models.user import User
            from app.constants.roles import Roles
            user = User.query.get(user_id)
            
            if not user:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.UNAUTHORIZED,
                    'message': 'Authentication required'
                }), 401
            
            # Check role-based permissions
            if user.is_admin:
                return f(*args, **kwargs)
            
            role = 'volunteer' if user.is_volunteer else 'user'
            if not Roles.has_permission(role, permission):
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.INSUFFICIENT_PERMISSIONS,
                    'message': f'Permission {permission} required'
                }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def log_activity(action):
    """Decorator to log user activity"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Execute the function
            response = f(*args, **kwargs)
            
            # Log the activity (in background)
            try:
                verify_jwt_in_request(optional=True)
                user_id = get_jwt_identity()
                
                if user_id:
                    from app.models.audit_log import AuditLog
                    from app.extensions import db
                    
                    audit = AuditLog(
                        user_id=user_id,
                        action=action,
                        endpoint=request.endpoint,
                        method=request.method,
                        ip_address=request.remote_addr,
                        user_agent=request.headers.get('User-Agent')
                    )
                    db.session.add(audit)
                    db.session.commit()
            except Exception as e:
                logger.warning(f"Failed to log activity: {str(e)}")
            
            return response
        return decorated_function
    return decorator

def validate_json(schema):
    """Decorator to validate JSON request body against a schema"""
    def decorator(f):
        @wraps(f)
        @handle_exceptions
        def decorated_function(*args, **kwargs):
            if not request.is_json:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.MISSING_FIELD,
                    'message': 'Request must be JSON'
                }), 400
            
            data = request.get_json()
            errors = schema.validate(data)
            
            if errors:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.VALIDATION_ERROR,
                    'message': 'Validation error',
                    'errors': errors
                }), 400
            
            return f(data=data, *args, **kwargs)
        return decorated_function
    return decorator