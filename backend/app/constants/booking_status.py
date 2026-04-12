"""
Booking status constants
"""
class BookingStatus:
    """Booking status constants"""
    
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"
    IN_PROGRESS = "in_progress"
    
    STATUS_DISPLAY = {
        PENDING: "Pending Confirmation",
        CONFIRMED: "Confirmed",
        COMPLETED: "Completed",
        CANCELLED: "Cancelled",
        NO_SHOW: "No Show",
        RESCHEDULED: "Rescheduled",
        IN_PROGRESS: "In Progress"
    }
    
    ACTIVE_STATUSES = [PENDING, CONFIRMED, IN_PROGRESS]
    COMPLETED_STATUSES = [COMPLETED, CANCELLED, NO_SHOW]