"""
User Profile model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class Profile(db.Model):
    """Extended user profile information"""
    __tablename__ = 'profiles'
    
    profile_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), unique=True, nullable=False)
    
    # Bio
    bio = db.Column(db.Text)
    occupation = db.Column(db.String(100))
    company = db.Column(db.String(100))
    location = db.Column(db.String(100))
    timezone = db.Column(db.String(50), default='Africa/Nairobi')
    
    # Emergency contact
    emergency_contact_name = db.Column(db.String(100))
    emergency_contact_phone = db.Column(db.String(20))
    emergency_contact_relation = db.Column(db.String(50))
    
    # Mental health info (optional)
    primary_concerns = db.Column(JSONB, default=[])
    diagnosis = db.Column(JSONB, default=[])  # Only if user chooses to share
    therapist_name = db.Column(db.String(100))
    therapist_phone = db.Column(db.String(20))
    therapist_email = db.Column(db.String(255))
    
    # Medications (optional)
    medications = db.Column(JSONB, default=[])
    
    # Goals
    wellness_goals = db.Column(JSONB, default=[])
    
    # Social links
    social_links = db.Column(JSONB, default={})
    
    # Onboarding
    onboarding_completed = db.Column(db.Boolean, default=False)
    onboarding_step = db.Column(db.Integer, default=0)
    
    # Stats
    total_sessions = db.Column(db.Integer, default=0)
    total_checkins = db.Column(db.Integer, default=0)
    current_streak = db.Column(db.Integer, default=0)
    longest_streak = db.Column(db.Integer, default=0)
    last_checkin_date = db.Column(db.Date)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def update_streak(self, checkin_date):
        """Update streak based on check-in"""
        from datetime import date, timedelta
        
        if not self.last_checkin_date:
            self.current_streak = 1
        elif self.last_checkin_date == checkin_date - timedelta(days=1):
            self.current_streak += 1
        elif self.last_checkin_date < checkin_date - timedelta(days=1):
            self.current_streak = 1
        
        if self.current_streak > self.longest_streak:
            self.longest_streak = self.current_streak
        
        self.last_checkin_date = checkin_date
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'bio': self.bio,
            'occupation': self.occupation,
            'company': self.company,
            'location': self.location,
            'timezone': self.timezone,
            'emergency_contact': {
                'name': self.emergency_contact_name,
                'phone': self.emergency_contact_phone,
                'relation': self.emergency_contact_relation
            } if self.emergency_contact_name else None,
            'primary_concerns': self.primary_concerns,
            'wellness_goals': self.wellness_goals,
            'onboarding_completed': self.onboarding_completed,
            'stats': {
                'total_sessions': self.total_sessions,
                'total_checkins': self.total_checkins,
                'current_streak': self.current_streak,
                'longest_streak': self.longest_streak
            }
        }
    
    def __repr__(self):
        return f'<Profile User:{self.user_id}>'