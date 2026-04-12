"""
Preference Schemas - Validation for user preferences
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class NotificationPreferencesSchema(Schema):
    """Notification preferences schema"""
    email = fields.Dict()
    sms = fields.Dict()
    push = fields.Dict()
    quiet_hours = fields.Dict()

class PrivacyPreferencesSchema(Schema):
    """Privacy preferences schema"""
    share_anonymous_data = fields.Bool()
    allow_analytics = fields.Bool()
    allow_cookies = fields.Bool()
    profile_visibility = fields.Str(validate=validate.OneOf(['public', 'private', 'circle_only']))
    show_last_seen = fields.Bool()
    show_activity_status = fields.Bool()
    show_mood_to_circle = fields.Bool()
    data_retention_days = fields.Int(validate=validate.Range(min=30, max=730))

class AIVoicePreferencesSchema(Schema):
    """AI voice preferences schema"""
    gender = fields.Str(validate=validate.OneOf(['male', 'female', 'neutral']))
    accent = fields.Str(validate=validate.OneOf(['ke', 'us', 'uk']))
    speed = fields.Float(validate=validate.Range(min=0.5, max=2.0))
    pitch = fields.Float(validate=validate.Range(min=0.5, max=2.0))
    auto_voice = fields.Bool()
    voice_activation = fields.Bool()

class AccessibilityPreferencesSchema(Schema):
    """Accessibility preferences schema"""
    screen_reader_optimized = fields.Bool()
    caption_preferences = fields.Dict()
    keyboard_navigation = fields.Bool()
    voice_navigation = fields.Bool()

class DashboardPreferencesSchema(Schema):
    """Dashboard preferences schema"""
    widgets = fields.List(fields.Dict())
    default_view = fields.Str(validate=validate.OneOf(['day', 'week', 'month']))
    show_metrics = fields.List(fields.Str())

class ContentPreferencesSchema(Schema):
    """Content preferences schema"""
    interests = fields.List(fields.Str())
    difficulty_level = fields.Str(validate=validate.OneOf(['beginner', 'intermediate', 'advanced']))
    daily_goal_minutes = fields.Int(validate=validate.Range(min=5, max=120))
    reminder_time = fields.Str(validate=validate.Regexp(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'))
    preferred_categories = fields.List(fields.Str())
    show_recommendations = fields.Bool()

class CommunicationPreferencesSchema(Schema):
    """Communication preferences schema"""
    preferred_method = fields.Str(validate=validate.OneOf(['chat', 'voice', 'video']))
    available_times = fields.List(fields.Dict())
    timezone = fields.Str()
    emergency_contact_method = fields.Str(validate=validate.OneOf(['sms', 'call', 'both']))

class UserPreferenceUpdateSchema(Schema):
    """User preference update schema"""
    theme = fields.Str(validate=validate.OneOf(['light', 'dark', 'system']))
    language = fields.Str(validate=validate.OneOf(['en', 'sw']))
    font_size = fields.Str(validate=validate.OneOf(['small', 'medium', 'large']))
    reduced_motion = fields.Bool()
    high_contrast = fields.Bool()
    color_scheme = fields.Str(validate=validate.OneOf(['blue', 'green', 'purple', 'warm']))
    notifications = fields.Nested(NotificationPreferencesSchema)
    privacy = fields.Nested(PrivacyPreferencesSchema)
    ai_voice = fields.Nested(AIVoicePreferencesSchema)
    accessibility = fields.Nested(AccessibilityPreferencesSchema)
    dashboard = fields.Nested(DashboardPreferencesSchema)
    content = fields.Nested(ContentPreferencesSchema)
    communication = fields.Nested(CommunicationPreferencesSchema)

class UserPreferenceSchema(Schema):
    """User preference response schema"""
    theme = fields.Str()
    language = fields.Str()
    font_size = fields.Str()
    reduced_motion = fields.Bool()
    high_contrast = fields.Bool()
    color_scheme = fields.Str()
    notifications = fields.Dict()
    privacy = fields.Dict()
    ai_voice = fields.Dict()
    accessibility = fields.Dict()
    dashboard = fields.Dict()
    content = fields.Dict()
    communication = fields.Dict()