"""
Daily Check-in Schemas - Validation for daily check-in requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class DailyCheckinCreateSchema(Schema):
    """Daily check-in creation schema"""
    date = fields.Date()
    mood_rating = fields.Int(validate=validate.Range(min=1, max=10))
    energy_level = fields.Int(validate=validate.Range(min=1, max=10))
    anxiety_level = fields.Int(validate=validate.Range(min=1, max=10))
    stress_level = fields.Int(validate=validate.Range(min=1, max=10))
    sleep_quality = fields.Int(validate=validate.Range(min=1, max=10))
    sleep_hours = fields.Float(validate=validate.Range(min=0, max=24))
    physical_feeling = fields.Int(validate=validate.Range(min=1, max=10))
    exercise_minutes = fields.Int(validate=validate.Range(min=0, max=1440))
    water_intake = fields.Int(validate=validate.Range(min=0, max=50))
    activities = fields.List(fields.Str())
    symptoms = fields.List(fields.Str())
    gratitude_entries = fields.List(fields.Str(), validate=validate.Length(max=10))
    wins = fields.Str(validate=validate.Length(max=500))
    challenges = fields.Str(validate=validate.Length(max=500))
    notes = fields.Str(validate=validate.Length(max=1000))
    tomorrow_goals = fields.List(fields.Str(), validate=validate.Length(max=5))
    self_care = fields.List(fields.Str())
    
    @validates_schema
    def validate_activities(self, data, **kwargs):
        """Validate activities list"""
        activities = data.get('activities', [])
        allowed_activities = ['exercised', 'meditated', 'socialized', 'worked', 'studied', 'walked', 'read', 'cooked', 'gardened', 'listened_music']
        for activity in activities:
            if activity not in allowed_activities:
                raise ValidationError(f'Invalid activity: {activity}. Allowed: {", ".join(allowed_activities)}', field_name='activities')

class DailyCheckinSchema(Schema):
    """Daily check-in response schema"""
    checkin_id = fields.Int()
    checkin_date = fields.Date()
    mood_rating = fields.Int()
    energy_level = fields.Int()
    anxiety_level = fields.Int()
    stress_level = fields.Int()
    sleep_quality = fields.Int()
    sleep_hours = fields.Float()
    physical_feeling = fields.Int()
    exercise_minutes = fields.Int()
    water_intake = fields.Int()
    activities = fields.List(fields.Str())
    symptoms = fields.List(fields.Str())
    gratitude_entries = fields.List(fields.Str())
    wins = fields.Str()
    challenges = fields.Str()
    notes = fields.Str()
    tomorrow_goals = fields.List(fields.Str())
    self_care = fields.List(fields.Str())
    wellness_score = fields.Float()
    streak_day = fields.Int()
    completed_at = fields.DateTime()

class CheckinHistorySchema(Schema):
    """Check-in history response schema"""
    history = fields.List(fields.Nested(DailyCheckinSchema))
    statistics = fields.Dict()
    period = fields.Dict()

class WeeklySummarySchema(Schema):
    """Weekly summary response schema"""
    period = fields.Dict()
    checkins_completed = fields.Int()
    wellness_trend = fields.List(fields.Dict())
    insights = fields.List(fields.Str())