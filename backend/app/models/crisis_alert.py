"""
Crisis Alert model for tracking crisis situations
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db
from app.constants.crisis_levels import CrisisLevel

class CrisisAlert(db.Model):
    """Crisis alert tracking model"""
    __tablename__ = 'crisis_alerts'
    
    alert_id = db.Column(db.Integer, primary_key=True)
    alert_reference = db.Column(db.String(50), unique=True, nullable=False)
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.conv_id'))
    volunteer_id = db.Column(db.Integer, db.ForeignKey('volunteers.volunteer_id'))
    
    # Detection details
    detection_method = db.Column(db.String(50))  # ai_keyword, ai_sentiment, user_trigger, manual
    risk_score = db.Column(db.Float, nullable=False)  # 0-100
    risk_level = db.Column(db.String(20))  # low, medium, high, critical
    
    # Trigger details
    trigger_keywords = db.Column(JSONB, default=[])
    trigger_messages = db.Column(JSONB, default=[])
    sentiment_scores = db.Column(JSONB, default={})
    
    # Context
    context = db.Column(JSONB, default={
        'time_of_day': None,
        'location': None,
        'session_duration': None,
        'previous_alerts': 0,
        'recent_mood_trend': None
    })
    
    # Escalation
    escalated = db.Column(db.Boolean, default=False)
    escalated_at = db.Column(db.DateTime)
    escalation_method = db.Column(db.String(50))  # volunteer, emergency, both
    escalation_details = db.Column(JSONB, default={})
    
    # Volunteer response
    volunteer_assigned_at = db.Column(db.DateTime)
    volunteer_response_time = db.Column(db.Integer)  # seconds
    volunteer_notes = db.Column(db.Text)
    
    # Resolution
    resolved = db.Column(db.Boolean, default=False)
    resolved_at = db.Column(db.DateTime)
    resolution_method = db.Column(db.String(50))  # volunteer, user, timeout, emergency
    resolution_notes = db.Column(db.Text)
    outcome = db.Column(db.String(50))  # resolved, referred, emergency, user_declined
    
    # Follow-up
    followup_required = db.Column(db.Boolean, default=True)
    followup_completed = db.Column(db.Boolean, default=False)
    followup_completed_at = db.Column(db.DateTime)
    followup_notes = db.Column(db.Text)
    
    # Timestamps
    detected_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_crisis_user', 'user_id', 'detected_at'),
        db.Index('idx_crisis_status', 'resolved', 'risk_level'),
        db.Index('idx_crisis_reference', 'alert_reference'),
    )
    
    def __init__(self, **kwargs):
        super(CrisisAlert, self).__init__(**kwargs)
        if not self.alert_reference:
            self.generate_alert_reference()
        self.set_risk_level()
    
    def generate_alert_reference(self):
        """Generate unique alert reference"""
        import random
        import string
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        self.alert_reference = f"CRS{timestamp}{random_chars}"
    
    def set_risk_level(self):
        """Set risk level based on score"""
        if self.risk_score >= 80:
            self.risk_level = CrisisLevel.CRITICAL
        elif self.risk_score >= 60:
            self.risk_level = CrisisLevel.HIGH
        elif self.risk_score >= 40:
            self.risk_level = CrisisLevel.MEDIUM
        else:
            self.risk_level = CrisisLevel.LOW
    
    def escalate_to_volunteer(self, volunteer_id, notes=None):
        """Escalate to volunteer"""
        self.escalated = True
        self.escalated_at = datetime.utcnow()
        self.escalation_method = 'volunteer'
        self.volunteer_id = volunteer_id
        self.volunteer_assigned_at = datetime.utcnow()
        if notes:
            self.escalation_details['notes'] = notes
        db.session.commit()
    
    def escalate_to_emergency(self, emergency_contact_notified=True):
        """Escalate to emergency services"""
        self.escalated = True
        self.escalated_at = datetime.utcnow()
        self.escalation_method = 'emergency'
        self.escalation_details['emergency_notified'] = emergency_contact_notified
        db.session.commit()
    
    def mark_resolved(self, method='volunteer', notes=None):
        """Mark alert as resolved"""
        self.resolved = True
        self.resolved_at = datetime.utcnow()
        self.resolution_method = method
        if notes:
            self.resolution_notes = notes
        db.session.commit()
    
    def record_volunteer_response(self, response_time_seconds, notes=None):
        """Record volunteer response metrics"""
        self.volunteer_response_time = response_time_seconds
        if notes:
            self.volunteer_notes = notes
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'alert_id': self.alert_id,
            'alert_reference': self.alert_reference,
            'risk_score': self.risk_score,
            'risk_level': self.risk_level,
            'detection_method': self.detection_method,
            'trigger_keywords': self.trigger_keywords,
            'escalated': self.escalated,
            'escalation_method': self.escalation_method,
            'resolved': self.resolved,
            'resolution_method': self.resolution_method,
            'volunteer_response_time': self.volunteer_response_time,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'escalated_at': self.escalated_at.isoformat() if self.escalated_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }
    
    def __repr__(self):
        return f'<CrisisAlert {self.alert_reference}: Level {self.risk_level}>'