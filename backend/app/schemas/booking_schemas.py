"""
Booking Schemas - Validation for booking requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError
from datetime import datetime, timedelta

class BookingCreateSchema(Schema):
    """Booking creation request schema"""
    volunteer_id = fields.Int(required=True)
    scheduled_start = fields.DateTime(required=True)
    duration_minutes = fields.Int(missing=30, validate=validate.Range(min=15, max=120))
    session_type = fields.Str(missing='initial', validate=validate.OneOf(['initial', 'followup', 'crisis', 'therapy', 'consultation']))
    session_mode = fields.Str(missing='voice', validate=validate.OneOf(['voice', 'video', 'chat', 'in_person']))
    topics = fields.List(fields.Str(), validate=validate.Length(max=10))
    user_notes = fields.Str(validate=validate.Length(max=500))
    
    @validates_schema
    def validate_schedule(self, data, **kwargs):
        """Validate schedule time"""
        scheduled_start = data.get('scheduled_start')
        if scheduled_start:
            now = datetime.utcnow()
            if scheduled_start < now:
                raise ValidationError('Cannot schedule in the past', field_name='scheduled_start')
            if scheduled_start < now + timedelta(hours=1):
                raise ValidationError('Must schedule at least 1 hour in advance', field_name='scheduled_start')
            if scheduled_start > now + timedelta(days=30):
                raise ValidationError('Cannot schedule more than 30 days in advance', field_name='scheduled_start')

class BookingUpdateSchema(Schema):
    """Booking update request schema"""
    scheduled_start = fields.DateTime()
    duration_minutes = fields.Int(validate=validate.Range(min=15, max=120))
    session_type = fields.Str(validate=validate.OneOf(['initial', 'followup', 'crisis', 'therapy', 'consultation']))
    session_mode = fields.Str(validate=validate.OneOf(['voice', 'video', 'chat', 'in_person']))
    topics = fields.List(fields.Str(), validate=validate.Length(max=10))
    user_notes = fields.Str(validate=validate.Length(max=500))
    status = fields.Str(validate=validate.OneOf(['pending', 'confirmed', 'cancelled']))
    
    @validates_schema
    def validate_schedule_update(self, data, **kwargs):
        """Validate schedule update"""
        scheduled_start = data.get('scheduled_start')
        if scheduled_start:
            now = datetime.utcnow()
            if scheduled_start < now:
                raise ValidationError('Cannot schedule in the past', field_name='scheduled_start')
            if scheduled_start < now + timedelta(hours=1):
                raise ValidationError('Must schedule at least 1 hour in advance', field_name='scheduled_start')

class BookingCancelSchema(Schema):
    """Booking cancellation request schema"""
    reason = fields.Str(validate=validate.Length(max=200))

class BookingRescheduleSchema(Schema):
    """Booking reschedule request schema"""
    new_start = fields.DateTime(required=True)
    duration_minutes = fields.Int(missing=30, validate=validate.Range(min=15, max=120))
    
    @validates_schema
    def validate_new_start(self, data, **kwargs):
        """Validate new start time"""
        new_start = data.get('new_start')
        if new_start:
            now = datetime.utcnow()
            if new_start < now:
                raise ValidationError('Cannot schedule in the past', field_name='new_start')
            if new_start < now + timedelta(hours=1):
                raise ValidationError('Must schedule at least 1 hour in advance', field_name='new_start')

class BookingFeedbackSchema(Schema):
    """Booking feedback request schema"""
    rating = fields.Int(required=True, validate=validate.Range(min=1, max=5))
    feedback = fields.Str(validate=validate.Length(max=500))

class BookingSchema(Schema):
    """Booking response schema"""
    booking_id = fields.Int()
    booking_reference = fields.Str()
    user_id = fields.Int()
    volunteer_id = fields.Int()
    scheduled_start = fields.DateTime()
    scheduled_end = fields.DateTime()
    duration_minutes = fields.Int()
    session_type = fields.Str()
    session_mode = fields.Str()
    status = fields.Str()
    topics = fields.List(fields.Str())
    user_notes = fields.Str()
    meeting_link = fields.Str()
    user_rating = fields.Int()
    created_at = fields.DateTime()