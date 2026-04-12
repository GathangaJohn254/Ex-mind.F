"""
Booking Validator - Validation for booking-related data
"""
from datetime import datetime, timedelta
from typing import Dict, Any, Tuple

class BookingValidator:
    """Validator for booking data"""

    ALLOWED_SESSION_TYPES = ['initial', 'followup', 'crisis', 'therapy', 'consultation']
    ALLOWED_SESSION_MODES = ['voice', 'video', 'chat', 'in_person']
    ALLOWED_STATUSES = ['pending', 'confirmed', 'completed', 'cancelled', 'no_show', 'rescheduled']
    MIN_DURATION = 15
    MAX_DURATION = 120
    MIN_ADVANCE_HOURS = 1
    MAX_ADVANCE_DAYS = 30

    @staticmethod
    def validate_session_type(session_type: str) -> Tuple[bool, str]:
        """Validate session type"""
        if not session_type:
            return False, "Session type is required"
        
        if session_type not in BookingValidator.ALLOWED_SESSION_TYPES:
            return False, f"Invalid session type. Allowed: {', '.join(BookingValidator.ALLOWED_SESSION_TYPES)}"
        
        return True, ""

    @staticmethod
    def validate_session_mode(mode: str) -> Tuple[bool, str]:
        """Validate session mode"""
        if not mode:
            return False, "Session mode is required"
        
        if mode not in BookingValidator.ALLOWED_SESSION_MODES:
            return False, f"Invalid session mode. Allowed: {', '.join(BookingValidator.ALLOWED_SESSION_MODES)}"
        
        return True, ""

    @staticmethod
    def validate_duration(duration: int) -> Tuple[bool, str]:
        """Validate session duration"""
        if not duration:
            return False, "Duration is required"
        
        if duration < BookingValidator.MIN_DURATION:
            return False, f"Duration must be at least {BookingValidator.MIN_DURATION} minutes"
        
        if duration > BookingValidator.MAX_DURATION:
            return False, f"Duration cannot exceed {BookingValidator.MAX_DURATION} minutes"
        
        return True, ""

    @staticmethod
    def validate_schedule(scheduled_start: datetime) -> Tuple[bool, str]:
        """Validate schedule time"""
        if not scheduled_start:
            return False, "Schedule time is required"
        
        now = datetime.utcnow()
        
        # Check if in past
        if scheduled_start < now:
            return False, "Cannot schedule in the past"
        
        # Check if too far in future
        max_future = now + timedelta(days=BookingValidator.MAX_ADVANCE_DAYS)
        if scheduled_start > max_future:
            return False, f"Cannot schedule more than {BookingValidator.MAX_ADVANCE_DAYS} days in advance"
        
        # Check if too soon
        min_future = now + timedelta(hours=BookingValidator.MIN_ADVANCE_HOURS)
        if scheduled_start < min_future:
            return False, f"Schedule must be at least {BookingValidator.MIN_ADVANCE_HOURS} hour in advance"
        
        return True, ""

    @staticmethod
    def validate_status(status: str) -> Tuple[bool, str]:
        """Validate booking status"""
        if not status:
            return True, ""  # Optional for updates
        
        if status not in BookingValidator.ALLOWED_STATUSES:
            return False, f"Invalid status. Allowed: {', '.join(BookingValidator.ALLOWED_STATUSES)}"
        
        return True, ""

    @staticmethod
    def validate_booking_data(data: Dict[str, Any]) -> Dict[str, list]:
        """Validate complete booking data"""
        errors = {}
        
        # Session type
        if 'session_type' in data:
            valid, msg = BookingValidator.validate_session_type(data['session_type'])
            if not valid:
                errors['session_type'] = [msg]
        
        # Session mode
        if 'session_mode' in data:
            valid, msg = BookingValidator.validate_session_mode(data['session_mode'])
            if not valid:
                errors['session_mode'] = [msg]
        
        # Duration
        if 'duration_minutes' in data:
            valid, msg = BookingValidator.validate_duration(data['duration_minutes'])
            if not valid:
                errors['duration_minutes'] = [msg]
        
        # Schedule
        if 'scheduled_start' in data:
            valid, msg = BookingValidator.validate_schedule(data['scheduled_start'])
            if not valid:
                errors['scheduled_start'] = [msg]
        
        # Topics length
        if 'topics' in data and len(data['topics']) > 10:
            errors['topics'] = ["Cannot have more than 10 topics"]
        
        return errors

    @staticmethod
    def validate_reschedule_data(data: Dict[str, Any]) -> Dict[str, list]:
        """Validate reschedule request data"""
        errors = {}
        
        if 'new_start' not in data:
            errors['new_start'] = ["New start time is required"]
        else:
            valid, msg = BookingValidator.validate_schedule(data['new_start'])
            if not valid:
                errors['new_start'] = [msg]
        
        return errors