"""
Permission constants for RBAC
"""
class Permissions:
    """Permission constants"""
    
    # User permissions
    VIEW_PROFILE = "user:view_profile"
    EDIT_PROFILE = "user:edit_profile"
    DELETE_ACCOUNT = "user:delete_account"
    
    # Mood permissions
    VIEW_MOOD = "mood:view"
    CREATE_MOOD = "mood:create"
    EDIT_MOOD = "mood:edit"
    DELETE_MOOD = "mood:delete"
    VIEW_MOOD_HISTORY = "mood:view_history"
    
    # Journal permissions
    VIEW_JOURNAL = "journal:view"
    CREATE_JOURNAL = "journal:create"
    EDIT_JOURNAL = "journal:edit"
    DELETE_JOURNAL = "journal:delete"
    SHARE_JOURNAL = "journal:share"
    
    # Booking permissions
    VIEW_BOOKINGS = "booking:view"
    CREATE_BOOKING = "booking:create"
    EDIT_BOOKING = "booking:edit"
    CANCEL_BOOKING = "booking:cancel"
    RESCHEDULE_BOOKING = "booking:reschedule"
    
    # Donation permissions
    VIEW_DONATIONS = "donation:view"
    CREATE_DONATION = "donation:create"
    VIEW_RECEIPT = "donation:view_receipt"
    
    # Circle permissions
    VIEW_CIRCLE = "circle:view"
    INVITE_MEMBER = "circle:invite"
    REMOVE_MEMBER = "circle:remove"
    EDIT_PERMISSIONS = "circle:edit_permissions"
    
    # Crisis permissions
    VIEW_ALERTS = "crisis:view"
    ESCALATE = "crisis:escalate"
    RESOLVE = "crisis:resolve"
    
    # Admin permissions
    ADMIN_ACCESS = "admin:access"
    ADMIN_VIEW_USERS = "admin:view_users"
    ADMIN_MANAGE_USERS = "admin:manage_users"
    ADMIN_VIEW_REPORTS = "admin:view_reports"
    ADMIN_GENERATE_REPORTS = "admin:generate_reports"
    ADMIN_VIEW_DONATIONS = "admin:view_donations"
    ADMIN_MANAGE_VOLUNTEERS = "admin:manage_volunteers"
    ADMIN_VIEW_AUDIT = "admin:view_audit"
    ADMIN_SYSTEM_CONFIG = "admin:system_config"
    
    # Volunteer permissions
    VOLUNTEER_ACCESS = "volunteer:access"
    VOLUNTEER_VIEW_ALERTS = "volunteer:view_alerts"
    VOLUNTEER_HANDLE_CRISIS = "volunteer:handle_crisis"
    VOLUNTEER_VIEW_HISTORY = "volunteer:view_history"
    VOLUNTEER_ADD_NOTES = "volunteer:add_notes"
    
    # Resource permissions
    RESOURCE_VIEW = "resource:view"
    RESOURCE_LIKE = "resource:like"
    RESOURCE_SAVE = "resource:save"
    RESOURCE_COMPLETE = "resource:complete"
    RESOURCE_CREATE = "resource:create"
    RESOURCE_EDIT = "resource:edit"
    RESOURCE_DELETE = "resource:delete"