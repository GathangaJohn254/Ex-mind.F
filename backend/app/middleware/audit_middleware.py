"""
Audit logging middleware
"""
from flask import request, g
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.utils.logger import get_logger
from app.models.audit_log import AuditLog
from app.extensions import db

logger = get_logger(__name__)

class AuditMiddleware:
    """Audit logging middleware for sensitive operations"""
    
    # Operations to audit
    AUDIT_OPERATIONS = [
        'POST', 'PUT', 'PATCH', 'DELETE'
    ]
    
    # Paths to exclude from audit
    EXCLUDE_PATHS = [
        '/health',
        '/metrics',
        '/static',
        '/uploads'
    ]
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize with Flask app"""
        app.after_request(self.audit_request)
    
    def audit_request(self, response):
        """Audit request after processing"""
        # Skip if not an audit-worthy operation
        if request.method not in self.AUDIT_OPERATIONS:
            return response
        
        # Skip excluded paths
        for path in self.EXCLUDE_PATHS:
            if request.path.startswith(path):
                return response
        
        # Try to get user ID
        user_id = None
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
        except Exception:
            pass
        
        # Don't audit if no user
        if not user_id:
            return response
        
        # Create audit log (asynchronously)
        try:
            audit = AuditLog(
                user_id=user_id,
                action=f"{request.method}_{request.endpoint or 'unknown'}",
                resource_type=request.path.split('/')[-2] if '/' in request.path else None,
                resource_id=request.view_args.get('id') if request.view_args else None,
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent'),
                method=request.method,
                endpoint=request.path,
                status='success' if response.status_code < 400 else 'failure'
            )
            
            # Add response status to metadata
            audit.metadata = {
                'status_code': response.status_code,
                'response_success': response.status_code < 400
            }
            
            db.session.add(audit)
            db.session.commit()
        except Exception as e:
            logger.warning(f"Failed to create audit log: {str(e)}")
        
        return response