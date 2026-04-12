"""
Payment status constants
"""
class PaymentStatus:
    """Payment status constants"""
    
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    
    STATUS_DISPLAY = {
        PENDING: "Pending",
        PROCESSING: "Processing",
        COMPLETED: "Completed",
        FAILED: "Failed",
        REFUNDED: "Refunded",
        CANCELLED: "Cancelled",
        EXPIRED: "Expired"
    }
    
    COMPLETED_STATUSES = [COMPLETED]
    FAILED_STATUSES = [FAILED, CANCELLED, EXPIRED]
    ACTIVE_STATUSES = [PENDING, PROCESSING]