"""
Enum definitions for the application
"""
from enum import Enum, auto

class UserRole(Enum):
    """User role enumeration"""
    USER = "user"
    VOLUNTEER = "volunteer"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class PaymentStatus(Enum):
    """Payment status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"
    EXPIRED = "expired"

class BookingStatus(Enum):
    """Booking status enumeration"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"
    IN_PROGRESS = "in_progress"

class CrisisLevel(Enum):
    """Crisis level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class NotificationType(Enum):
    """Notification type enumeration"""
    CRISIS_ALERT = "crisis_alert"
    BOOKING_REMINDER = "booking_reminder"
    BOOKING_CONFIRMATION = "booking_confirmation"
    DONATION_RECEIPT = "donation_receipt"
    CIRCLE_INVITE = "circle_invite"
    DAILY_REMINDER = "daily_reminder"
    SYSTEM_UPDATE = "system_update"

class DonationType(Enum):
    """Donation type enumeration"""
    ONE_TIME = "one-time"
    MONTHLY = "monthly"
    ANNUAL = "annual"

class SessionMode(Enum):
    """Session mode enumeration"""
    VOICE = "voice"
    VIDEO = "video"
    CHAT = "chat"
    IN_PERSON = "in_person"

class Language(Enum):
    """Language enumeration"""
    ENGLISH = "en"
    SWAHILI = "sw"

class ActivityType(Enum):
    """Activity type enumeration"""
    LOGIN = "login"
    LOGOUT = "logout"
    REGISTER = "register"
    DONATION = "donation"
    BOOKING = "booking"
    CRISIS_ALERT = "crisis_alert"
    JOURNAL_ENTRY = "journal_entry"
    MOOD_ENTRY = "mood_entry"
    CHECKIN = "checkin"
    CHAT = "chat"

class ReportType(Enum):
    """Report type enumeration"""
    DONATION = "donation"
    CRISIS = "crisis"
    USER_ACTIVITY = "user_activity"
    SYSTEM_HEALTH = "system_health"
    VOLUNTEER = "volunteer"

class ReportFormat(Enum):
    """Report format enumeration"""
    JSON = "json"
    CSV = "csv"
    EXCEL = "excel"
    PDF = "pdf"