"""
User Preferences model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class UserPreference(db.Model):
    """User preferences and settings"""
    __tablename__ = 'user_preferences'
    
    pref_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), unique=True, nullable=False)
    
    # UI Preferences
    theme = db.Column(db.String(20), default='light')  # light, dark, system
    language = db.Column(db.String(10), default='en')  # en, sw
    font_size = db.Column(db.String(10), default='medium')  # small, medium, large
    reduced_motion = db.Column(db.Boolean, default=False)
    high_contrast = db.Column(db.Boolean, default=False)
    color_scheme = db.Column(db.String(20), default='blue')  # blue, green, purple, warm
    
    # Notification Preferences
    notifications = db.Column(JSONB, default={
        'email': {
            'daily_reminder': True,
            'weekly_summary': True,
            'crisis_alert': True,
            'booking_confirmation': True,
            'donation_receipt': True,
            'marketing': False,
            'new_resource': True,
            'circle_activity': True
        },
        'sms': {
            'crisis_alert': True,
            'booking_reminder': True,
            'donation_receipt': False,
            'checkin_reminder': False
        },
        'push': {
            'daily_checkin': True,
            'mood_reminder': True,
            'crisis_alert': True,
            'message_received': True,
            'booking_reminder': True,
            'circle_message': True
        },
        'quiet_hours': {
            'enabled': False,
            'start': '22:00',
            'end': '08:00',
            'timezone': 'Africa/Nairobi'
        }
    })
    
    # Privacy Preferences
    privacy = db.Column(JSONB, default={
        'share_anonymous_data': True,
        'allow_analytics': True,
        'allow_cookies': True,
        'profile_visibility': 'private',  # public, private, circle_only
        'show_last_seen': False,
        'show_activity_status': False,
        'show_mood_to_circle': False,
        'data_retention_days': 365
    })
    
    # AI Voice Preferences
    ai_voice = db.Column(JSONB, default={
        'gender': 'neutral',  # male, female, neutral
        'accent': 'ke',  # ke, us, uk
        'speed': 1.0,  # 0.5 - 2.0
        'pitch': 1.0,  # 0.5 - 2.0
        'auto_voice': True,  # Auto switch to voice mode
        'voice_activation': False  # Wake word detection
    })
    
    # Accessibility Preferences
    accessibility = db.Column(JSONB, default={
        'screen_reader_optimized': False,
        'caption_preferences': {
            'enabled': False,
            'size': 'medium',
            'color': 'white',
            'background': 'black'
        },
        'keyboard_navigation': False,
        'voice_navigation': False
    })
    
    # Dashboard Preferences
    dashboard = db.Column(JSONB, default={
        'widgets': [
            {'id': 'mood', 'position': 1, 'visible': True, 'size': 'medium'},
            {'id': 'checkin', 'position': 2, 'visible': True, 'size': 'medium'},
            {'id': 'quote', 'position': 3, 'visible': True, 'size': 'small'},
            {'id': 'progress', 'position': 4, 'visible': True, 'size': 'medium'},
            {'id': 'resources', 'position': 5, 'visible': True, 'size': 'medium'},
            {'id': 'circle', 'position': 6, 'visible': True, 'size': 'small'}
        ],
        'default_view': 'week',  # day, week, month
        'show_metrics': ['mood', 'sleep', 'activities']
    })
    
    # Content Preferences
    content = db.Column(JSONB, default={
        'interests': [],
        'difficulty_level': 'beginner',
        'daily_goal_minutes': 10,
        'reminder_time': '09:00',
        'preferred_categories': [],
        'show_recommendations': True
    })
    
    # Communication Preferences
    communication = db.Column(JSONB, default={
        'preferred_method': 'chat',  # chat, voice, video
        'available_times': [],
        'timezone': 'Africa/Nairobi',
        'emergency_contact_method': 'sms'  # sms, call, both
    })
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def update_preferences(self, category, updates):
        """Update specific preference category"""
        if hasattr(self, category):
            current = getattr(self, category)
            if isinstance(current, dict):
                # Deep merge dictionaries
                self._deep_merge(current, updates)
                setattr(self, category, current)
                db.session.commit()
                return True
        return False
    
    def _deep_merge(self, original, updates):
        """Deep merge two dictionaries"""
        for key, value in updates.items():
            if key in original and isinstance(original[key], dict) and isinstance(value, dict):
                self._deep_merge(original[key], value)
            else:
                original[key] = value
    
    def reset_to_defaults(self):
        """Reset all preferences to defaults"""
        self.theme = 'light'
        self.language = 'en'
        self.font_size = 'medium'
        self.reduced_motion = False
        self.high_contrast = False
        self.notifications = self.__class__.notifications.default.arg
        self.privacy = self.__class__.privacy.default.arg
        self.ai_voice = self.__class__.ai_voice.default.arg
        self.accessibility = self.__class__.accessibility.default.arg
        self.dashboard = self.__class__.dashboard.default.arg
        self.content = self.__class__.content.default.arg
        self.communication = self.__class__.communication.default.arg
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'theme': self.theme,
            'language': self.language,
            'font_size': self.font_size,
            'reduced_motion': self.reduced_motion,
            'high_contrast': self.high_contrast,
            'color_scheme': self.color_scheme,
            'notifications': self.notifications,
            'privacy': self.privacy,
            'ai_voice': self.ai_voice,
            'accessibility': self.accessibility,
            'dashboard': self.dashboard,
            'content': self.content,
            'communication': self.communication
        }
    
    def __repr__(self):
        return f'<UserPreference User:{self.user_id}>'