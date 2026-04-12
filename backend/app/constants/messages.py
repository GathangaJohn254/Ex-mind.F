"""
Success and error messages
"""
class Messages:
    """Message constants"""
    
    # Auth messages
    LOGIN_SUCCESS = "Login successful"
    LOGOUT_SUCCESS = "Logout successful"
    REGISTER_SUCCESS = "Registration successful"
    PASSWORD_RESET_SENT = "Password reset link sent to email"
    PASSWORD_RESET_SUCCESS = "Password reset successful"
    EMAIL_VERIFIED = "Email verified successfully"
    
    # User messages
    USER_CREATED = "User created successfully"
    USER_UPDATED = "User updated successfully"
    USER_DELETED = "User deleted successfully"
    USER_RESTORED = "User restored successfully"
    PROFILE_UPDATED = "Profile updated successfully"
    
    # Donation messages
    DONATION_CREATED = "Donation created successfully"
    DONATION_COMPLETED = "Donation completed successfully"
    DONATION_RECEIPT_SENT = "Donation receipt sent to email"
    PAYMENT_INITIATED = "Payment initiated. Check your phone to complete payment."
    
    # Booking messages
    BOOKING_CREATED = "Booking created successfully"
    BOOKING_CONFIRMED = "Booking confirmed"
    BOOKING_CANCELLED = "Booking cancelled"
    BOOKING_RESCHEDULED = "Booking rescheduled successfully"
    
    # Chat messages
    MESSAGE_SENT = "Message sent successfully"
    CONVERSATION_STARTED = "Conversation started"
    CONVERSATION_ENDED = "Conversation ended"
    
    # Crisis messages
    CRISIS_DETECTED = "Crisis detected. Support is available."
    CRISIS_ESCALATED = "Crisis escalated to volunteer"
    CRISIS_RESOLVED = "Crisis resolved"
    
    # Circle messages
    CIRCLE_INVITE_SENT = "Circle invite sent"
    CIRCLE_JOINED = "Joined circle successfully"
    CIRCLE_LEFT = "Left circle successfully"
    
    # Checkin messages
    CHECKIN_COMPLETED = "Daily check-in completed"
    CHECKIN_REMINDER = "Time for your daily check-in"
    
    # General
    SUCCESS = "Operation successful"
    CREATED = "Resource created successfully"
    UPDATED = "Resource updated successfully"
    DELETED = "Resource deleted successfully"
    
    # Error messages
    ERROR_UNAUTHORIZED = "Unauthorized access"
    ERROR_FORBIDDEN = "Access forbidden"
    ERROR_NOT_FOUND = "Resource not found"
    ERROR_VALIDATION = "Validation error"
    ERROR_SERVER = "Internal server error"
    ERROR_RATE_LIMIT = "Too many requests. Please try again later."
    ERROR_INVALID_CREDENTIALS = "Invalid email or password"
    ERROR_ACCOUNT_LOCKED = "Account locked. Please contact support."
    ERROR_EMAIL_EXISTS = "Email already registered"
    ERROR_PHONE_EXISTS = "Phone number already registered"