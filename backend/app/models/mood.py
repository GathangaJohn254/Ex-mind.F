"""
Mood tracking model
"""
from datetime import datetime, date
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class Mood(db.Model):
    """Mood tracking entries"""
    __tablename__ = 'moods'
    
    mood_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    
    # Date
    mood_date = db.Column(db.Date, default=date.today, nullable=False)
    
    # Mood scores (1-10)
    overall_mood = db.Column(db.Integer)  # 1-10
    anxiety_level = db.Column(db.Integer)  # 1-10
    stress_level = db.Column(db.Integer)  # 1-10
    energy_level = db.Column(db.Integer)  # 1-10
    calmness_level = db.Column(db.Integer)  # 1-10
    happiness_level = db.Column(db.Integer)  # 1-10
    
    # Emotions (multiple selections)
    emotions = db.Column(JSONB, default=[])  # ['happy', 'sad', 'anxious', etc.]
    
    # Factors affecting mood
    factors = db.Column(JSONB, default={
        'sleep': None,
        'exercise': None,
        'social': None,
        'work': None,
        'health': None,
        'medication': None
    })
    
    # Journal/notes
    notes = db.Column(db.Text)
    
    # Triggers/events
    triggers = db.Column(JSONB, default=[])
    
    # Location (optional)
    location = db.Column(db.String(200))
    
    # Weather (optional)
    weather = db.Column(JSONB, default={})
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'mood_date', name='unique_user_mood_date'),
        db.Index('idx_mood_user_date', 'user_id', 'mood_date'),
    )
    
    @property
    def average_mood(self):
        """Calculate average mood score"""
        scores = [
            self.overall_mood,
            self.anxiety_level,
            self.stress_level,
            self.energy_level,
            self.calmness_level,
            self.happiness_level
        ]
        valid_scores = [s for s in scores if s is not None]
        if valid_scores:
            return sum(valid_scores) / len(valid_scores)
        return None
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'mood_id': self.mood_id,
            'mood_date': self.mood_date.isoformat(),
            'overall_mood': self.overall_mood,
            'anxiety_level': self.anxiety_level,
            'stress_level': self.stress_level,
            'energy_level': self.energy_level,
            'calmness_level': self.calmness_level,
            'happiness_level': self.happiness_level,
            'average_mood': self.average_mood,
            'emotions': self.emotions,
            'factors': self.factors,
            'notes': self.notes,
            'triggers': self.triggers,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Mood {self.mood_id}: User {self.user_id} Date {self.mood_date}>'