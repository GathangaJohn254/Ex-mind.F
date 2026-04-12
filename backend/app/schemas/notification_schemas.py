"""
Notification Schemas - Validation for notifications
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class NotificationSchema(Schema):
    """Notification response schema"""
    notification_id = fields.Int()
    type = fields.Str()
    title = fields.Str()
    message = fields.Str()
    action_url = fields.Str()
    action_type = fields.Str()
    action_id = fields.Str()
    read = fields.Bool()
    priority = fields.Str()
    metadata = fields.Dict()
    created_at = fields.DateTime()
    read_at = fields.DateTime()

class NotificationListSchema(Schema):
    """Notification list response schema"""
    notifications = fields.List(fields.Nested(NotificationSchema))
    unread_count = fields.Int()
    pagination = fields.Dict()

class NotificationMarkReadSchema(Schema):
    """Mark notification as read schema"""
    notification_ids = fields.List(fields.Int(), required=True, validate=validate.Length(min=1))
    
    @validates_schema
    def validate_ids(self, data, **kwargs):
        """Validate notification IDs"""
        if not data.get('notification_ids'):
            raise ValidationError('At least one notification ID is required')

class NotificationPreferencesSchema(Schema):
    """Notification preferences update schema"""
    email = fields.Dict()
    sms = fields.Dict()
    push = fields.Dict()
    quiet_hours = fields.Dict()
    
    class QuietHoursSchema(Schema):
        enabled = fields.Bool()
        start = fields.Str(validate=validate.Regexp(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'))
        end = fields.Str(validate=validate.Regexp(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'))
        timezone = fields.Str()

class NotificationTypeSchema(Schema):
    """Notification type response schema"""
    types = fields.List(fields.Str())
    priorities = fields.Dict()

class NotificationStatsSchema(Schema):
    """Notification statistics schema"""
    total_sent = fields.Int()
    total_read = fields.Int()
    read_rate = fields.Float()
    by_type = fields.Dict()
    by_priority = fields.Dict()
    last_24h = fields.Int()