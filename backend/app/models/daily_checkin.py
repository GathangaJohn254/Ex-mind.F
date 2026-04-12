"""
Daily Check-in model
"""
from datetime import datetime, date, timedelta
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class DailyCheckin(db.Model):
    """Daily wellness check-in model"""
    __tablename__ = 'daily_checkins'
    
    checkin_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    checkin_date = db.Column(db.Date, default=date.today, nullable=False)
    
    # Mood assessment (1-10)
    mood_rating = db.Column(db.Integer)
    energy_level = db.Column(db.Integer)
    anxiety_level = db.Column(db.Integer)
    stress_level = db.Column(db.Integer)
    sleep_quality = db.Column(db.Integer)
    sleep_hours = db.Column(db.Float)
    
    # Physical health
    physical_feeling = db.Column(db.Integer)  # 1-10
    exercise_minutes = db.Column(db.Integer)
    water_intake = db.Column(db.Integer)  # glasses
    
    # Activities (multiple selections)
    activities = db.Column(JSONB, default=[])  # exercised, meditated, socialized, worked, studied, etc.
    
    # Symptoms
    symptoms = db.Column(JSONB, default=[])  # headache, fatigue, nausea, etc.
    
    # Gratitude (3 things)
    gratitude_entries = db.Column(JSONB, default=[])
    
    # Reflections
    wins = db.Column(db.Text)  # What went well
    challenges = db.Column(db.Text)  # What was challenging
    notes = db.Column(db.Text)
    
    # Goals for tomorrow
    tomorrow_goals = db.Column(JSONB, default=[])
    
    # Self-care activities
    self_care = db.Column(JSONB, default=[])
    
    # Risk assessment
    risk_score = db.Column(db.Float)  # Calculated risk score
    risk_factors = db.Column(JSONB, default={})
    
    # Completed
    completed = db.Column(db.Boolean, default=True)
    completed_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Streak tracking
    streak_day = db.Column(db.Integer, default=1)
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'checkin_date', name='unique_user_checkin'),
        db.Index('idx_checkin_user_date', 'user_id', 'checkin_date'),
        db.Index('idx_checkin_date', 'checkin_date'),
    )
    
    def calculate_wellness_score(self):
        """Calculate overall wellness score (0-100)"""
        scores = []
        
        # Mood (30% weight)
        if self.mood_rating:
            scores.append(self.mood_rating * 3)
        
        # Energy (20% weight)
        if self.energy_level:
            scores.append(self.energy_level * 2)
        
        # Invert anxiety and stress (higher is worse)
        if self.anxiety_level:
            scores.append((11 - self.anxiety_level) * 2)
        if self.stress_level:
            scores.append((11 - self.stress_level) * 2)
        
        # Sleep (15% weight)
        if self.sleep_quality:
            scores.append(self.sleep_quality * 1.5)
        
        # Physical (15% weight)
        if self.physical_feeling:
            scores.append(self.physical_feeling * 1.5)
        
        if scores:
            return sum(scores) / len(scores) * 10  # Scale to 0-100
        return None
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'checkin_id': self.checkin_id,
            'checkin_date': self.checkin_date.isoformat(),
            'mood_rating': self.mood_rating,
            'energy_level': self.energy_level,
            'anxiety_level': self.anxiety_level,
            'stress_level': self.stress_level,
            'sleep_quality': self.sleep_quality,
            'sleep_hours': float(self.sleep_hours) if self.sleep_hours else None,
            'physical_feeling': self.physical_feeling,
            'exercise_minutes': self.exercise_minutes,
            'water_intake': self.water_intake,
            'activities': self.activities,
            'symptoms': self.symptoms,
            'gratitude_entries': self.gratitude_entries,
            'wins': self.wins,
            'challenges': self.challenges,
            'notes': self.notes,
            'tomorrow_goals': self.tomorrow_goals,
            'self_care': self.self_care,
            'wellness_score': self.calculate_wellness_score(),
            'streak_day': self.streak_day,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def __repr__(self):
        return f'<DailyCheckin User:{self.user_id} Date:{self.checkin_date}>'