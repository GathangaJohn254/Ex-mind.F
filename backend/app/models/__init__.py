"""
Models initialization
"""
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import declarative_base

# Create base class for models
Base = declarative_base()

#import all models
from app.models.user import User
from app.models.profile import Profile
from app.models.conversation import Conversation
from app.models.mood import Mood
from app.models.journal import Journal
from app.models.booking import Booking
from app.models.donation import Donation
from app.models.mpesa_transaction import MpesaTransaction
from app.models.circle_support import CircleSupport
from app.models.daily_checkin import DailyCheckin
from app.models.learning_resource import LearningResource, ResourceCompletion
from app.models.user_preference import UserPreference
from app.models.report import Report
from app.models.crisis_alert import CrisisAlert
from app.models.volunteer import Volunteer
from app.models.notification import Notification
from app.models.audit_log import AuditLog
from app.models.support_network import SupportNetwork

__all__ = [
    'User',
    'Profile',
    'Conversation',
    'Mood',
    'Journal',
    'Booking',
    'Donation',
    'MpesaTransaction',
    'CircleSupport',
    'DailyCheckin',
    'LearningResource',
    'ResourceCompletion',
    'UserPreference',
    'Report',
    'CrisisAlert',
    'Volunteer',
    'Notification',
    'AuditLog',
    'SupportNetwork'
]