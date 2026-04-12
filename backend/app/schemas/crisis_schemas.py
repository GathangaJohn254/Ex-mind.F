"""
Crisis Schemas - Validation for crisis-related requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class CrisisDetectionSchema(Schema):
    """Crisis detection request schema"""
    message = fields.Str(required=True, validate=validate.Length(min=1, max=5000))
    context = fields.Dict()
    conversation_id = fields.Int()

class CrisisAlertSchema(Schema):
    """Crisis alert response schema"""
    alert_id = fields.Int()
    alert_reference = fields.Str()
    user_id = fields.Int()
    risk_score = fields.Float()
    risk_level = fields.Str()
    detection_method = fields.Str()
    trigger_keywords = fields.List(fields.Str())
    escalated = fields.Bool()
    escalation_method = fields.Str()
    resolved = fields.Bool()
    resolution_method = fields.Str()
    volunteer_response_time = fields.Int()
    detected_at = fields.DateTime()
    escalated_at = fields.DateTime()
    resolved_at = fields.DateTime()

class CrisisEscalateSchema(Schema):
    """Crisis escalation request schema"""
    volunteer_id = fields.Int()
    emergency_contact = fields.Bool(missing=False)
    notes = fields.Str(validate=validate.Length(max=500))

class CrisisResolveSchema(Schema):
    """Crisis resolution request schema"""
    resolution_notes = fields.Str(validate=validate.Length(max=1000))
    outcome = fields.Str(validate=validate.OneOf(['resolved', 'referred', 'emergency', 'user_declined']))

class SafetyPlanSchema(Schema):
    """Safety plan schema"""
    warning_signs = fields.List(fields.Str(), required=True)
    coping_strategies = fields.List(fields.Str(), required=True)
    social_contacts = fields.List(fields.Dict(), required=True)
    professional_contacts = fields.List(fields.Dict(), required=True)
    safe_environments = fields.List(fields.Str(), required=True)
    reason_to_live = fields.List(fields.Str(), required=True)
    restrictions = fields.List(fields.Str())
    emergency_plan = fields.Dict()
    
    class ContactSchema(Schema):
        name = fields.Str(required=True)
        phone = fields.Str(required=True)
        relation = fields.Str()

class SafetyPlanUpdateSchema(Schema):
    """Safety plan update schema"""
    warning_signs = fields.List(fields.Str())
    coping_strategies = fields.List(fields.Str())
    social_contacts = fields.List(fields.Dict())
    professional_contacts = fields.List(fields.Dict())
    safe_environments = fields.List(fields.Str())
    reason_to_live = fields.List(fields.Str())
    restrictions = fields.List(fields.Str())
    emergency_plan = fields.Dict()

class EmergencyContactSchema(Schema):
    """Emergency contact schema"""
    name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    phone = fields.Str(required=True, validate=validate.Length(min=10, max=15))
    relation = fields.Str(required=True, validate=validate.Length(min=2, max=50))
    is_primary = fields.Bool(missing=False)
    
    @validates_schema
    def validate_phone(self, data, **kwargs):
        """Validate phone number format"""
        phone = data.get('phone', '')
        import re
        phone_digits = re.sub(r'\D', '', phone)
        if not (len(phone_digits) == 9 and phone_digits.startswith('7') or
                len(phone_digits) == 10 and phone_digits.startswith('07') or
                len(phone_digits) == 12 and phone_digits.startswith('254')):
            raise ValidationError('Invalid Kenyan phone number format', field_name='phone')