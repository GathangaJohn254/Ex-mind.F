"""
Notification type constants
"""
class NotificationType:
    """Notification type constants"""
    
    # System notifications
    SYSTEM = "system"
    UPDATE = "update"
    MAINTENANCE = "maintenance"
    
    # Crisis notifications
    CRISIS_ALERT = "crisis_alert"
    CRISIS_ESCALATED = "crisis_escalated"
    CRISIS_RESOLVED = "crisis_resolved"
    
    # Reminder notifications
    CHECKIN_REMINDER = "checkin_reminder"
    MOOD_REMINDER = "mood_reminder"
    BOOKING_REMINDER = "booking_reminder"
    
    # Booking notifications
    BOOKING_CREATED = "booking_created"
    BOOKING_CONFIRMED = "booking_confirmed"
    BOOKING_CANCELLED = "booking_cancelled"
    BOOKING_RESCHEDULED = "booking_rescheduled"
    BOOKING_STARTING = "booking_starting"
    
    # Donation notifications
    DONATION_RECEIVED = "donation_received"
    DONATION_RECEIPT = "donation_receipt"
    
    # Circle notifications
    CIRCLE_INVITE = "circle_invite"
    CIRCLE_JOINED = "circle_joined"
    CIRCLE_LEFT = "circle_left"
    CIRCLE_ACTIVITY = "circle_activity"
    
    # Content notifications
    NEW_RESOURCE = "new_resource"
    RESOURCE_RECOMMENDATION = "resource_recommendation"
    
    # Achievement notifications
    STREAK_MILESTONE = "streak_milestone"
    ACHIEVEMENT_UNLOCKED = "achievement_unlocked"
    
    # User notifications
    WELCOME = "welcome"
    PROFILE_COMPLETED = "profile_completed"
    
    PRIORITY_MAP = {
        CRISIS_ALERT: "urgent",
        CRISIS_ESCALATED: "urgent",
        BOOKING_STARTING: "high",
        BOOKING_REMINDER: "high",
        CIRCLE_INVITE: "high",
        DONATION_RECEIVED: "normal",
        NEW_RESOURCE: "low",
        ACHIEVEMENT_UNLOCKED: "low",
    }
    
    @classmethod
    def get_priority(cls, notification_type):
        """Get priority for notification type"""
        return cls.PRIORITY_MAP.get(notification_type, "normal")