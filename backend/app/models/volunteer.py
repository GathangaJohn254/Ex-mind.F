"""
Volunteer model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class Volunteer(db.Model):
    """Volunteer model for Befrienders Kenya volunteers"""
    __tablename__ = 'volunteers'
    
    volunteer_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), unique=True, nullable=False)
    
    # Personal info
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    
    # Volunteer details
    volunteer_number = db.Column(db.String(50), unique=True)
    join_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')  # active, inactive, suspended, training
    
    # Training
    training_completed = db.Column(db.Boolean, default=False)
    training_level = db.Column(db.String(50), default='basic')  # basic, intermediate, advanced
    training_certified_at = db.Column(db.DateTime)
    certifications = db.Column(JSONB, default=[])  # List of certifications
    
    # Availability
    availability = db.Column(JSONB, default={
        'monday': [],
        'tuesday': [],
        'wednesday': [],
        'thursday': [],
        'friday': [],
        'saturday': [],
        'sunday': []
    })
    timezone = db.Column(db.String(50), default='Africa/Nairobi')
    
    # Expertise areas
    expertise = db.Column(JSONB, default=[])  # anxiety, depression, crisis, etc.
    languages = db.Column(JSONB, default=['en'])  # en, sw
    
    # Performance metrics
    total_sessions = db.Column(db.Integer, default=0)
    total_crisis_handled = db.Column(db.Integer, default=0)
    avg_response_time = db.Column(db.Integer, default=0)  # seconds
    avg_rating = db.Column(db.Float, default=0)
    rating_count = db.Column(db.Integer, default=0)
    
    # Current status
    is_online = db.Column(db.Boolean, default=False)
    current_load = db.Column(db.Integer, default=0)  # Number of active sessions
    max_concurrent = db.Column(db.Integer, default=3)
    last_active = db.Column(db.DateTime)
    
    # Supervision
    supervisor_id = db.Column(db.Integer, db.ForeignKey('volunteers.volunteer_id'))
    supervision_notes = db.Column(JSONB, default=[])
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    supervisor = db.relationship('Volunteer', remote_side=[volunteer_id])
    user = db.relationship('User')
    
    __table_args__ = (
        db.Index('idx_volunteer_status', 'status'),
        db.Index('idx_volunteer_online', 'is_online'),
        db.Index('idx_volunteer_number', 'volunteer_number'),
    )
    
    def __init__(self, **kwargs):
        super(Volunteer, self).__init__(**kwargs)
        if not self.volunteer_number:
            self.generate_volunteer_number()
    
    def generate_volunteer_number(self):
        """Generate unique volunteer number"""
        import random
        import string
        timestamp = datetime.utcnow().strftime('%Y%m')
        random_chars = ''.join(random.choices(string.digits, k=4))
        self.volunteer_number = f"VOL{timestamp}{random_chars}"
    
    @property
    def full_name(self):
        """Get full name"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def go_online(self):
        """Set volunteer as online"""
        self.is_online = True
        self.last_active = datetime.utcnow()
        db.session.commit()
    
    def go_offline(self):
        """Set volunteer as offline"""
        self.is_online = False
        db.session.commit()
    
    def can_take_session(self):
        """Check if volunteer can take another session"""
        return self.is_online and self.current_load < self.max_concurrent
    
    def start_session(self):
        """Increment current load"""
        self.current_load += 1
        db.session.commit()
    
    def end_session(self):
        """Decrement current load"""
        self.current_load = max(0, self.current_load - 1)
        db.session.commit()
    
    def add_rating(self, rating):
        """Add a rating from user"""
        total = (self.avg_rating * self.rating_count) + rating
        self.rating_count += 1
        self.avg_rating = total / self.rating_count
        db.session.commit()
    
    def record_session(self, crisis=False):
        """Record a completed session"""
        self.total_sessions += 1
        if crisis:
            self.total_crisis_handled += 1
        db.session.commit()
    
    def update_availability(self, day, slots):
        """Update availability for a specific day"""
        self.availability[day] = slots
        db.session.commit()
    
    def is_available_at(self, datetime_obj):
        """Check if volunteer is available at given time"""
        day = datetime_obj.strftime('%A').lower()
        time_str = datetime_obj.strftime('%H:%M')
        
        if day in self.availability:
            for slot in self.availability[day]:
                if slot.get('start') <= time_str <= slot.get('end'):
                    return True
        return False
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'volunteer_id': self.volunteer_id,
            'volunteer_number': self.volunteer_number,
            'full_name': self.full_name,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'status': self.status,
            'training_level': self.training_level,
            'expertise': self.expertise,
            'languages': self.languages,
            'is_online': self.is_online,
            'current_load': self.current_load,
            'total_sessions': self.total_sessions,
            'avg_rating': self.avg_rating,
            'join_date': self.join_date.isoformat() if self.join_date else None,
            'last_active': self.last_active.isoformat() if self.last_active else None
        }
    
    def __repr__(self):
        return f'<Volunteer {self.volunteer_number}: {self.full_name}>'