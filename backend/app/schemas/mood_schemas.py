"""
Mood Schemas - Validation for mood tracking
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class MoodCreateSchema(Schema):
    """Mood entry creation schema"""
    mood_date = fields.Date()
    overall_mood = fields.Int(required=True, validate=validate.Range(min=1, max=10))
    anxiety_level = fields.Int(validate=validate.Range(min=1, max=10))
    stress_level = fields.Int(validate=validate.Range(min=1, max=10))
    energy_level = fields.Int(validate=validate.Range(min=1, max=10))
    calmness_level = fields.Int(validate=validate.Range(min=1, max=10))
    happiness_level = fields.Int(validate=validate.Range(min=1, max=10))
    emotions = fields.List(fields.Str())
    factors = fields.Dict()
    notes = fields.Str(validate=validate.Length(max=1000))
    triggers = fields.List(fields.Str())
    location = fields.Str(validate=validate.Length(max=200))
    weather = fields.Dict()
    
    @validates_schema
    def validate_emotions(self, data, **kwargs):
        """Validate emotions list"""
        emotions = data.get('emotions', [])
        allowed_emotions = ['happy', 'sad', 'anxious', 'angry', 'calm', 'excited', 'tired', 'stressed', 'hopeful', 'grateful', 'lonely', 'peaceful']
        for emotion in emotions:
            if emotion not in allowed_emotions:
                raise ValidationError(f'Invalid emotion: {emotion}. Allowed: {", ".join(allowed_emotions)}', field_name='emotions')

class MoodUpdateSchema(Schema):
    """Mood entry update schema"""
    overall_mood = fields.Int(validate=validate.Range(min=1, max=10))
    anxiety_level = fields.Int(validate=validate.Range(min=1, max=10))
    stress_level = fields.Int(validate=validate.Range(min=1, max=10))
    energy_level = fields.Int(validate=validate.Range(min=1, max=10))
    calmness_level = fields.Int(validate=validate.Range(min=1, max=10))
    happiness_level = fields.Int(validate=validate.Range(min=1, max=10))
    emotions = fields.List(fields.Str())
    factors = fields.Dict()
    notes = fields.Str(validate=validate.Length(max=1000))
    triggers = fields.List(fields.Str())

class MoodSchema(Schema):
    """Mood entry response schema"""
    mood_id = fields.Int()
    mood_date = fields.Date()
    overall_mood = fields.Int()
    anxiety_level = fields.Int()
    stress_level = fields.Int()
    energy_level = fields.Int()
    calmness_level = fields.Int()
    happiness_level = fields.Int()
    average_mood = fields.Float()
    emotions = fields.List(fields.Str())
    factors = fields.Dict()
    notes = fields.Str()
    triggers = fields.List(fields.Str())
    created_at = fields.DateTime()

class MoodHistorySchema(Schema):
    """Mood history response schema"""
    moods = fields.List(fields.Nested(MoodSchema))
    statistics = fields.Dict()
    trends = fields.Dict()
    pagination = fields.Dict()

class MoodTrendSchema(Schema):
    """Mood trend analysis schema"""
    period = fields.Str()
    trend_direction = fields.Str()
    percentage_change = fields.Float()
    best_day = fields.Str()
    worst_day = fields.Str()
    average_mood = fields.Float()
    data_points = fields.List(fields.Dict())