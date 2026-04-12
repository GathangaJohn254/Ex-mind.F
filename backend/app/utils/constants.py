"""
Constants
"""
class Constants:
    """Application constants"""

    # App Info
    APP_NAME = "Ex-Mind"
    APP_VERSION = "1.0.0"
    APP_URL = "https://ex-mind.health"

    # Date Formats
    DATE_FORMAT = "%Y-%m-%d"
    DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
    ISO_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"

    # Pagination
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100

    # File Uploads
    MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {
        'image': ['png', 'jpg', 'jpeg', 'gif'],
        'document': ['pdf', 'doc', 'docx', 'txt'],
        'audio': ['mp3', 'wav', 'm4a'],
        'video': ['mp4', 'webm']
    }

    # Rate Limiting
    DEFAULT_RATE_LIMIT = 100  # per minute
    AUTH_RATE_LIMIT = 10  # per 5 minutes
    CRISIS_RATE_LIMIT = 30  # per minute
    DONATION_RATE_LIMIT = 20  # per minute
    CHAT_RATE_LIMIT = 100  # per minute

    # Session
    SESSION_TIMEOUT = 30 * 60  # 30 minutes
    REMEMBER_ME_DAYS = 30

    # M-Pesa
    MPESA_MIN_AMOUNT = 10
    MPESA_MAX_AMOUNT = 150000
    MPESA_SHORTCODE = "174379"
    MPESA_CALLBACK_TIMEOUT = 30  # seconds

    # Crisis
    CRISIS_THRESHOLD_LOW = 0.3
    CRISIS_THRESHOLD_MEDIUM = 0.5
    CRISIS_THRESHOLD_HIGH = 0.7
    CRISIS_THRESHOLD_CRITICAL = 0.85

    # AI
    AI_MAX_HISTORY = 50
    AI_MAX_RESPONSE_LENGTH = 500
    AI_CONTEXT_WINDOW = 10

    # Notifications
    NOTIFICATION_EXPIRY_DAYS = 30
    REMINDER_HOURS = [24, 1]  # Send reminders 24h and 1h before

    # Cache
    CACHE_DEFAULT_TTL = 300  # 5 minutes
    CACHE_USER_TTL = 3600  # 1 hour
    CACHE_AI_TTL = 1800  # 30 minutes

    # Health Check
    HEALTH_CHECK_INTERVAL = 60  # seconds
    HEALTH_CHECK_TIMEOUT = 5  # seconds