"""
Journal Schemas - Validation for journal entries
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class JournalCreateSchema(Schema):
    """Journal entry creation schema"""
    title = fields.Str(validate=validate.Length(max=200))
    content = fields.Str(required=True, validate=validate.Length(min=1, max=10000))
    entry_type = fields.Str(missing='personal', validate=validate.OneOf(['personal', 'gratitude', 'reflection', 'therapy']))
    mood_id = fields.Int()
    mood_date = fields.Date()
    tags = fields.List(fields.Str(), validate=validate.Length(max=10))
    is_private = fields.Bool(missing=True)
    attachments = fields.List(fields.Str())
    
    @validates_schema
    def validate_mood_reference(self, data, **kwargs):
        """Validate either mood_id or mood_date is provided"""
        if data.get('mood_id') and data.get('mood_date'):
            raise ValidationError('Cannot provide both mood_id and mood_date')
        # Either is optional, so no further validation needed

class JournalUpdateSchema(Schema):
    """Journal entry update schema"""
    title = fields.Str(validate=validate.Length(max=200))
    content = fields.Str(validate=validate.Length(min=1, max=10000))
    entry_type = fields.Str(validate=validate.OneOf(['personal', 'gratitude', 'reflection', 'therapy']))
    tags = fields.List(fields.Str(), validate=validate.Length(max=10))
    is_private = fields.Bool()
    attachments = fields.List(fields.Str())

class JournalShareSchema(Schema):
    """Journal sharing schema"""
    share_with = fields.List(fields.Int(), required=True, validate=validate.Length(min=1))
    
    @validates_schema
    def validate_share_with(self, data, **kwargs):
        """Validate share_with list"""
        if not data.get('share_with'):
            raise ValidationError('At least one member ID is required')

class JournalSchema(Schema):
    """Journal entry response schema"""
    journal_id = fields.Int()
    user_id = fields.Int()
    title = fields.Str()
    content = fields.Str()
    entry_type = fields.Str()
    mood_id = fields.Int()
    tags = fields.List(fields.Str())
    sentiment_score = fields.Float()
    sentiment_label = fields.Str()
    keywords = fields.List(fields.Str())
    summary = fields.Str()
    is_private = fields.Bool()
    shared_with = fields.List(fields.Int())
    attachments = fields.List(fields.Str())
    created_at = fields.DateTime()
    updated_at = fields.DateTime()

class JournalListSchema(Schema):
    """Journal list response schema"""
    entries = fields.List(fields.Nested(JournalSchema))
    pagination = fields.Dict()
    stats = fields.Dict()

class JournalStatsSchema(Schema):
    """Journal statistics schema"""
    total_entries = fields.Int()
    avg_sentiment = fields.Float()
    by_type = fields.Dict()
    by_sentiment = fields.Dict()
    recent_activity = fields.List(fields.Dict())