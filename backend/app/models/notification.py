"""
Notification model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class Notification(db.Model):
    """Notification model for user alerts"""
    __tablename__ = 'notifications'
    
    notification_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    
    # Notification details
    type = db.Column(db.String(50), nullable=False)  # crisis, reminder, booking, donation, circle, system
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    
    # Deep link
    action_url = db.Column(db.String(500))
    action_type = db.Column(db.String(50))  # chat, booking, donation, journal, mood, profile
    action_id = db.Column(db.String(100))  # ID of the related entity
    
    # Status
    read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime)
    delivered = db.Column(db.Boolean, default=False)
    delivered_at = db.Column(db.DateTime)
    
    # Priority
    priority = db.Column(db.String(20), default='normal')  # low, normal, high, urgent
    
    # Channels
    channels = db.Column(JSONB, default=['in_app'])  # in_app, email, sms, push
    
    # Metadata
    metadata = db.Column(JSONB, default={})
    
    # Expiration
    expires_at = db.Column(db.DateTime)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_notification_user', 'user_id', 'read', 'created_at'),
        db.Index('idx_notification_type', 'type'),
        db.Index('idx_notification_priority', 'priority'),
    )
    
    def mark_read(self):
        """Mark notification as read"""
        self.read = True
        self.read_at = datetime.utcnow()
        db.session.commit()
    
    def mark_delivered(self, channel=None):
        """Mark notification as delivered"""
        self.delivered = True
        self.delivered_at = datetime.utcnow()
        if channel and channel not in self.metadata.get('delivered_via', []):
            if 'delivered_via' not in self.metadata:
                self.metadata['delivered_via'] = []
            self.metadata['delivered_via'].append(channel)
        db.session.commit()
    
    def is_expired(self):
        """Check if notification has expired"""
        if self.expires_at:
            return datetime.utcnow() > self.expires_at
        return False
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'notification_id': self.notification_id,
            'type': self.type,
            'title': self.title,
            'message': self.message,
            'action_url': self.action_url,
            'action_type': self.action_type,
            'action_id': self.action_id,
            'read': self.read,
            'priority': self.priority,
            'metadata': self.metadata,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'read_at': self.read_at.isoformat() if self.read_at else None
        }
    
    def __repr__(self):
        return f'<Notification {self.notification_id}: {self.title[:50]}>'