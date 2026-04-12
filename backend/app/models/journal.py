"""
Journal entries model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class Journal(db.Model):
    """Journal entries for users"""
    __tablename__ = 'journals'
    
    journal_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    
    # Content
    title = db.Column(db.String(200))
    content = db.Column(db.Text, nullable=False)
    entry_type = db.Column(db.String(50), default='personal')  # personal, gratitude, reflection, therapy
    
    # Mood association (optional)
    mood_id = db.Column(db.Integer, db.ForeignKey('moods.mood_id'))
    
    # Tags
    tags = db.Column(JSONB, default=[])
    
    # AI analysis
    sentiment_score = db.Column(db.Float)  # -1 to 1
    sentiment_label = db.Column(db.String(20))  # positive, negative, neutral
    keywords = db.Column(JSONB, default=[])
    summary = db.Column(db.Text)  # AI-generated summary
    
    # Privacy
    is_private = db.Column(db.Boolean, default=True)
    shared_with = db.Column(JSONB, default=[])  # Circle members who can view
    
    # Attachments
    attachments = db.Column(JSONB, default=[])  # URLs to files
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    mood = db.relationship('Mood')
    
    __table_args__ = (
        db.Index('idx_journal_user_date', 'user_id', 'created_at'),
        db.Index('idx_journal_type', 'entry_type'),
    )
    
    def analyze_sentiment(self):
        """Analyze sentiment of journal entry"""
        from app.services.sentiment_service import SentimentService
        service = SentimentService()
        result = service.analyze(self.content)
        self.sentiment_score = result['score']
        self.sentiment_label = result['label']
        self.keywords = result.get('keywords', [])
        self.summary = result.get('summary', '')
        db.session.commit()
        return result
    
    def share_with_circle(self, circle_member_ids):
        """Share journal with circle members"""
        if not self.shared_with:
            self.shared_with = []
        self.shared_with.extend(circle_member_ids)
        self.shared_with = list(set(self.shared_with))  # Remove duplicates
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'journal_id': self.journal_id,
            'title': self.title,
            'content': self.content,
            'entry_type': self.entry_type,
            'tags': self.tags,
            'sentiment_score': self.sentiment_score,
            'sentiment_label': self.sentiment_label,
            'keywords': self.keywords,
            'summary': self.summary,
            'is_private': self.is_private,
            'attachments': self.attachments,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Journal {self.journal_id}: User {self.user_id}>'