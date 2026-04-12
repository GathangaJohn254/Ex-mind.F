"""
Circle of Support model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class CircleSupport(db.Model):
    """Circle of Support network model"""
    __tablename__ = 'circle_support'
    
    circle_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    
    # Relationship
    relationship = db.Column(db.String(50))  # family, friend, therapist, doctor, partner, parent, sibling
    nickname = db.Column(db.String(100))
    
    # Permissions (what this member can see)
    permissions = db.Column(JSONB, default={
        'view_mood': False,
        'view_journal': False,
        'receive_crisis_alerts': True,
        'view_checkins': False,
        'view_progress': False,
        'contact_volunteer': False,
        'view_profile': True,
        'send_messages': True
    })
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    is_emergency_contact = db.Column(db.Boolean, default=False)
    
    # Invitation
    invitation_token = db.Column(db.String(100), unique=True)
    invitation_sent_at = db.Column(db.DateTime)
    invitation_accepted_at = db.Column(db.DateTime)
    invitation_expires_at = db.Column(db.DateTime)
    
    # Notification preferences for this member
    notification_prefs = db.Column(JSONB, default={
        'crisis_alert': 'immediate',  # immediate, daily, none
        'mood_update': 'none',
        'journal_update': 'none',
        'checkin_reminder': 'none'
    })
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'member_id', name='unique_circle_member'),
        db.Index('idx_circle_user', 'user_id', 'is_active'),
        db.Index('idx_circle_member', 'member_id'),
        db.Index('idx_circle_token', 'invitation_token'),
    )
    
    def generate_invitation_token(self):
        """Generate unique invitation token"""
        import secrets
        self.invitation_token = secrets.token_urlsafe(32)
        from datetime import timedelta
        self.invitation_expires_at = datetime.utcnow() + timedelta(days=7)
        return self.invitation_token
    
    def accept_invitation(self):
        """Accept circle invitation"""
        self.is_active = True
        self.is_verified = True
        self.invitation_accepted_at = datetime.utcnow()
        db.session.commit()
    
    def update_permissions(self, permissions):
        """Update member permissions"""
        self.permissions.update(permissions)
        db.session.commit()
    
    def can_view(self, resource_type):
        """Check if member can view a resource type"""
        return self.permissions.get(f'view_{resource_type}', False)
    
    def to_dict(self):
        """Convert to dictionary"""
        from app.models.user import User
        member = User.query.get(self.member_id)
        
        return {
            'circle_id': self.circle_id,
            'member_id': self.member_id,
            'name': member.full_name if member else None,
            'email': member.email if member else None,
            'photo_url': member.photo_url if member else None,
            'relationship': self.relationship,
            'nickname': self.nickname,
            'permissions': self.permissions,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'is_emergency_contact': self.is_emergency_contact,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<CircleSupport User:{self.user_id} Member:{self.member_id}>'