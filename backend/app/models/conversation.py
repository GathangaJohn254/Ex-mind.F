"""
Conversation model for AI and volunteer chats
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class Conversation(db.Model):
    """Conversation model for tracking chats"""
    __tablename__ = 'conversations'
    
    conv_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    
    # Conversation metadata
    session_id = db.Column(db.String(100), unique=True, index=True)
    conversation_type = db.Column(db.String(20))  # ai, volunteer, crisis
    status = db.Column(db.String(20), default='active')  # active, closed, escalated
    
    # Content (can be large, so use JSON)
    messages = db.Column(JSONB, default=[])
    
    # AI analysis
    sentiment_scores = db.Column(JSONB, default=[])  # Track sentiment over time
    average_sentiment = db.Column(db.Float)
    crisis_flags = db.Column(JSONB, default=[])
    detected_intents = db.Column(JSONB, default=[])
    
    # Topics discussed
    topics = db.Column(JSONB, default=[])
    
    # Volunteer info (if applicable)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('volunteers.volunteer_id'))
    handoff_time = db.Column(db.DateTime)
    
    # Escalation
    escalated = db.Column(db.Boolean, default=False)
    escalation_time = db.Column(db.DateTime)
    crisis_alert_id = db.Column(db.Integer, db.ForeignKey('crisis_alerts.alert_id'))
    
    # Timestamps
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    crisis_alert = db.relationship('CrisisAlert', foreign_keys=[crisis_alert_id])
    volunteer = db.relationship('Volunteer')
    
    __table_args__ = (
        db.Index('idx_conversation_user', 'user_id', 'created_at'),
        db.Index('idx_conversation_type', 'conversation_type', 'status'),
    )
    
    def add_message(self, sender, content, message_type='text'):
        """Add a message to the conversation"""
        message = {
            'id': len(self.messages) + 1,
            'sender': sender,  # 'user', 'ai', 'volunteer'
            'content': content,
            'type': message_type,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if not self.messages:
            self.messages = []
        
        self.messages.append(message)
        db.session.commit()
        
        return message
    
    def end_conversation(self):
        """End the conversation"""
        self.status = 'closed'
        self.ended_at = datetime.utcnow()
        db.session.commit()
    
    def escalate_to_volunteer(self, volunteer_id, crisis_alert_id=None):
        """Escalate conversation to volunteer"""
        self.status = 'escalated'
        self.volunteer_id = volunteer_id
        self.escalated = True
        self.escalation_time = datetime.utcnow()
        if crisis_alert_id:
            self.crisis_alert_id = crisis_alert_id
        db.session.commit()
    
    def get_transcript(self):
        """Get conversation transcript"""
        transcript = []
        for msg in self.messages:
            transcript.append(f"[{msg['timestamp']}] {msg['sender']}: {msg['content']}")
        return '\n'.join(transcript)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'conv_id': self.conv_id,
            'session_id': self.session_id,
            'conversation_type': self.conversation_type,
            'status': self.status,
            'message_count': len(self.messages),
            'average_sentiment': self.average_sentiment,
            'escalated': self.escalated,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'ended_at': self.ended_at.isoformat() if self.ended_at else None,
            'last_message': self.messages[-1] if self.messages else None
        }
    
    def __repr__(self):
        return f'<Conversation {self.conv_id}: User {self.user_id}>'