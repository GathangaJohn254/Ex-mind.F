"""
User model
"""
from datetime import datetime
from flask_jwt_extended import create_access_token, create_refresh_token
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db, bcrypt
from app.models.audit_log import AuditLog

class User(db.Model):
    """User account model"""
    __tablename__ = 'users'
    
    # Primary key
    user_id = db.Column(db.Integer, primary_key=True)
    
    # Authentication
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Personal info
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(20))
    photo_url = db.Column(db.String(500))
    
    # Preferences (stored as JSON)
    preferences = db.Column(JSONB, default={
        'language': 'en',
        'theme': 'light',
        'notifications': {
            'email': True,
            'sms': True,
            'push': True
        },
        'privacy': {
            'share_anonymous_data': True,
            'allow_analytics': True
        },
        'ai_voice': {
            'gender': 'neutral',
            'speed': 'normal',
            'pitch': 'normal'
        }
    })
    
    # Account status
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_volunteer = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    email_verified_at = db.Column(db.DateTime)
    phone_verified_at = db.Column(db.DateTime)
    
    # Relationships
    moods = db.relationship('Mood', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    journals = db.relationship('Journal', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    conversations = db.relationship('Conversation', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    donations = db.relationship('Donation', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    bookings = db.relationship('Booking', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    circle_memberships = db.relationship('CircleSupport', foreign_keys='CircleSupport.user_id', 
                                        backref='user', lazy='dynamic', cascade='all, delete-orphan')
    checkins = db.relationship('DailyCheckin', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if 'password' in kwargs:
            self.set_password(kwargs['password'])
    
    @property
    def full_name(self):
        """Get full name"""
        return f"{self.first_name} {self.last_name}".strip()
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def get_tokens(self):
        """Generate JWT tokens"""
        return {
            'access_token': create_access_token(identity=self.user_id),
            'refresh_token': create_refresh_token(identity=self.user_id)
        }
    
    def update_last_login(self):
        """Update last login timestamp"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def log_action(self, action, details=None):
        """Log user action for audit"""
        audit = AuditLog(
            user_id=self.user_id,
            action=action,
            details=details,
            ip_address=None  # Set from request context
        )
        db.session.add(audit)
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'user_id': self.user_id,
            'email': self.email,
            'phone': self.phone,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'gender': self.gender,
            'photo_url': self.photo_url,
            'preferences': self.preferences,
            'is_verified': self.is_verified,
            'is_volunteer': self.is_volunteer,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f'<User {self.email}>'