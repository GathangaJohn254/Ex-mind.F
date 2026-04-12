"""
Volunteer Schemas - Validation for volunteer requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class AvailabilitySlotSchema(Schema):
    """Availability slot schema"""
    start = fields.Str(required=True, validate=validate.Regexp(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'))
    end = fields.Str(required=True, validate=validate.Regexp(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$'))
    
    @validates_schema
    def validate_time_range(self, data, **kwargs):
        """Validate start time is before end time"""
        start = data.get('start')
        end = data.get('end')
        if start and end and start >= end:
            raise ValidationError('Start time must be before end time')

class AvailabilitySchema(Schema):
    """Volunteer availability schema"""
    monday = fields.List(fields.Nested(AvailabilitySlotSchema))
    tuesday = fields.List(fields.Nested(AvailabilitySlotSchema))
    wednesday = fields.List(fields.Nested(AvailabilitySlotSchema))
    thursday = fields.List(fields.Nested(AvailabilitySlotSchema))
    friday = fields.List(fields.Nested(AvailabilitySlotSchema))
    saturday = fields.List(fields.Nested(AvailabilitySlotSchema))
    sunday = fields.List(fields.Nested(AvailabilitySlotSchema))

class VolunteerProfileSchema(Schema):
    """Volunteer profile update schema"""
    first_name = fields.Str(validate=validate.Length(min=2, max=100))
    last_name = fields.Str(validate=validate.Length(min=2, max=100))
    phone = fields.Str(validate=validate.Length(min=10, max=15))
    expertise = fields.List(fields.Str())
    languages = fields.List(fields.Str(), validate=validate.ContainsOnly(['en', 'sw']))
    availability = fields.Nested(AvailabilitySchema)

class VolunteerStatusSchema(Schema):
    """Volunteer status update schema"""
    is_online = fields.Bool(required=True)

class VolunteerSessionSchema(Schema):
    """Volunteer session notes schema"""
    notes = fields.Str(required=True, validate=validate.Length(min=1, max=2000))
    is_private = fields.Bool(missing=False)

class VolunteerSessionCompleteSchema(Schema):
    """Volunteer session completion schema"""
    rating = fields.Int(validate=validate.Range(min=1, max=5))
    feedback = fields.Str(validate=validate.Length(max=500))
    notes = fields.Str(validate=validate.Length(max=1000))

class VolunteerDashboardSchema(Schema):
    """Volunteer dashboard response schema"""
    volunteer = fields.Dict()
    pending_crises = fields.List(fields.Dict())
    today_bookings = fields.List(fields.Dict())
    upcoming_bookings = fields.List(fields.Dict())
    recent_sessions = fields.List(fields.Dict())
    stats = fields.Dict()

class VolunteerStatsSchema(Schema):
    """Volunteer statistics schema"""
    total_sessions = fields.Int()
    sessions_in_period = fields.Int()
    completion_rate = fields.Float()
    crises_handled = fields.Int()
    crises_in_period = fields.Int()
    avg_response_time_seconds = fields.Float()
    avg_rating = fields.Float()
    rating_count = fields.Int()

class AvailableVolunteerSchema(Schema):
    """Available volunteer response schema"""
    volunteer_id = fields.Int()
    name = fields.Str()
    expertise = fields.List(fields.Str())
    languages = fields.List(fields.Str())
    rating = fields.Float()
    total_sessions = fields.Int()