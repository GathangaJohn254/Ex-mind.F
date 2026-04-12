"""
Authentication middleware
"""
from functools import wraps
from flask import request, jsonify, current_app
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity

from app.constants.error_codes import ErrorCodes

class AuthMiddleware:
    """Authentication middleware class"""
    
    @staticmethod
    def jwt_required(f):
        """Decorator to require JWT authentication"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                verify_jwt_in_request()
                user_id = get_jwt_identity()
                request.user_id = user_id
                return f(*args, **kwargs)
            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.INVALID_TOKEN,
                    'message': 'Invalid or expired token'
                }), 401
        return decorated_function
    
    @staticmethod
    def jwt_optional(f):
        """Decorator for optional JWT authentication"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                verify_jwt_in_request(optional=True)
                user_id = get_jwt_identity()
                request.user_id = user_id
            except Exception:
                request.user_id = None
            return f(*args, **kwargs)
        return decorated_function
    
    @staticmethod
    def require_permission(permission):
        """Decorator to require specific permission"""
        def decorator(f):
            @wraps(f)
            @AuthMiddleware.jwt_required
            def decorated_function(*args, **kwargs):
                user_id = request.user_id
                
                from app.models.user import User
                from app.constants.roles import Roles
                
                user = User.query.get(user_id)
                if not user:
                    return jsonify({
                        'success': False,
                        'error': ErrorCodes.USER_NOT_FOUND,
                        'message': 'User not found'
                    }), 404
                
                # Admin bypass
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