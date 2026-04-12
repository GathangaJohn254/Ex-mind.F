"""
Custom exceptions for the application
"""

class ExMindException(Exception):
    """Base exception for Ex-Mind application"""
    def __init__(self, message: str, code: str = None, status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code

class ValidationError(ExMindException):
    """Validation error exception"""
    def __init__(self, message: str, errors: dict = None):
        super().__init__(message, code="VALIDATION_ERROR", status_code=400)
        self.errors = errors

class AuthenticationError(ExMindException):
    """Authentication error exception"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, code="AUTH_ERROR", status_code=401)

class AuthorizationError(ExMindException):
    """Authorization error exception"""
    def __init__(self, message: str = "Permission denied"):
        super().__init__(message, code="AUTHZ_ERROR", status_code=403)

class NotFoundError(ExMindException):
    """Resource not found exception"""
    def __init__(self, resource: str, identifier: str = None):
        message = f"{resource} not found"
        if identifier:
            message = f"{resource} with identifier '{identifier}' not found"
        super().__init__(message, code="NOT_FOUND", status_code=404)

class ConflictError(ExMindException):
    """Resource conflict exception"""
    def __init__(self, message: str):
        super().__init__(message, code="CONFLICT", status_code=409)

class RateLimitError(ExMindException):
    """Rate limit exceeded exception"""
    def __init__(self, retry_after: int = 60):
        super().__init__(
            f"Rate limit exceeded. Try again in {retry_after} seconds.",
            code="RATE_LIMIT",
            status_code=429
        )
        self.retry_after = retry_after

class PaymentError(ExMindException):
    """Payment processing error exception"""
    def __init__(self, message: str):
        super().__init__(message, code="PAYMENT_ERROR", status_code=400)

class MpesaError(PaymentError):
    """M-Pesa specific error"""
    def __init__(self, message: str, result_code: str = None):
        super().__init__(message)
        self.result_code = result_code

class DatabaseError(ExMindException):
    """Database error exception"""
    def __init__(self, message: str):
        super().__init__(message, code="DB_ERROR", status_code=500)

class AIServiceError(ExMindException):
    """AI service error exception"""
    def __init__(self, message: str):
        super().__init__(message, code="AI_ERROR", status_code=500)

class CrisisDetectionError(AIServiceError):
    """Crisis detection specific error"""
    def __init__(self, message: str):
        super().__init__(message)

class NotificationError(ExMindException):
    """Notification service error"""
    def __init__(self, message: str):
        super().__init__(message, code="NOTIFICATION_ERROR", status_code=500)

class StorageError(ExMindException):
    """File storage error"""
    def __init__(self, message: str):
        super().__init__(message, code="STORAGE_ERROR", status_code=500)