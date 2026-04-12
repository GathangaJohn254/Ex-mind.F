"""
Circle Support Schemas - Validation for circle support requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class CircleInviteSchema(Schema):
    """Circle invite request schema"""
    email = fields.Email(required=True)
    relationship = fields.Str(required=True, validate=validate.OneOf(['family', 'friend', 'therapist', 'doctor', 'partner', 'parent', 'sibling']))
    nickname = fields.Str(validate=validate.Length(max=100))
    
    @validates_schema
    def validate_not_self(self, data, **kwargs):
        """Email will be checked against current user in controller"""

class CircleAcceptSchema(Schema):
    """Circle accept invitation schema"""
    token = fields.Str(required=True)

class CirclePermissionsSchema(Schema):
    """Circle permissions update schema"""
    view_mood = fields.Bool()
    view_journal = fields.Bool()
    receive_crisis_alerts = fields.Bool()
    view_checkins = fields.Bool()
    view_progress = fields.Bool()
    contact_volunteer = fields.Bool()
    view_profile = fields.Bool()
    send_messages = fields.Bool()

class CircleUpdateSchema(Schema):
    """Circle member update schema"""
    relationship = fields.Str(validate=validate.OneOf(['family', 'friend', 'therapist', 'doctor', 'partner', 'parent', 'sibling']))
    nickname = fields.Str(validate=validate.Length(max=100))
    permissions = fields.Nested(CirclePermissionsSchema)
    is_emergency_contact = fields.Bool()

class CircleMemberSchema(Schema):
    """Circle member response schema"""
    circle_id = fields.Int()
    member_id = fields.Int()
    name = fields.Str()
    email = fields.Email()
    photo_url = fields.Str()
    relationship = fields.Str()
    nickname = fields.Str()
    permissions = fields.Dict()
    is_active = fields.Bool()
    is_verified = fields.Bool()
    is_emergency_contact = fields.Bool()
    created_at = fields.DateTime()

class CircleListSchema(Schema):
    """Circle list response schema"""
    my_circle = fields.List(fields.Nested(CircleMemberSchema))
    member_of = fields.List(fields.Nested(CircleMemberSchema))