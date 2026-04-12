"""
Audit Log model for tracking all actions
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class AuditLog(db.Model):
    """Audit log for tracking all system actions"""
    __tablename__ = 'audit_logs'
    
    log_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='SET NULL'), index=True)
    
    # Action details
    action = db.Column(db.String(100), nullable=False)  # login, logout, create, update, delete, view, etc.
    resource_type = db.Column(db.String(50))  # user, donation, booking, journal, etc.
    resource_id = db.Column(db.String(100))  # ID of the resource
    resource_name = db.Column(db.String(200))  # Human-readable name
    
    # Request details
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    method = db.Column(db.String(10))  # GET, POST, PUT, DELETE
    endpoint = db.Column(db.String(200))
    
    # Changes
    old_values = db.Column(JSONB)
    new_values = db.Column(JSONB)
    
    # Status
    status = db.Column(db.String(20), default='success')  # success, failure
    error_message = db.Column(db.Text)
    
    # Metadata
    metadata = db.Column(JSONB, default={})
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_audit_user', 'user_id', 'created_at'),
        db.Index('idx_audit_action', 'action', 'created_at'),
        db.Index('idx_audit_resource', 'resource_type', 'resource_id'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'log_id': self.log_id,
            'user_id': self.user_id,
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'resource_name': self.resource_name,
            'ip_address': self.ip_address,
            'method': self.method,
            'endpoint': self.endpoint,
            'status': self.status,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<AuditLog {self.log_id}: {self.action}>'