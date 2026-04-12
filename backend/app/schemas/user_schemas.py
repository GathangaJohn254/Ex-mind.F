"""
User Schemas - Validation for user profile requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class ProfileUpdateSchema(Schema):
    """User profile update schema"""
    first_name = fields.Str(validate=validate.Length(min=2, max=100))
    last_name = fields.Str(validate=validate.Length(min=2, max=100))
    gender = fields.Str(validate=validate.OneOf(['male', 'female', 'other', 'prefer_not_to_say']))
    date_of_birth = fields.Date()
    photo_url = fields.Str(validate=validate.Length(max=500))
    bio = fields.Str(validate=validate.Length(max=500))
    occupation = fields.Str(validate=validate.Length(max=100))
    company = fields.Str(validate=validate.Length(max=100))
    location = fields.Str(validate=validate.Length(max=100))
    timezone = fields.Str()
    emergency_contact_name = fields.Str(validate=validate.Length(min=2, max=100))
    emergency_contact_phone = fields.Str(validate=validate.Length(min=10, max=15))
    emergency_contact_relation = fields.Str(validate=validate.Length(min=2, max=50))
    wellness_goals = fields.List(fields.Str())

class EmailChangeSchema(Schema):
    """Email change request schema"""
    new_email = fields.Email(required=True)
    password = fields.Str(required=True)

class PhoneChangeSchema(Schema):
    """Phone change request schema"""
    new_phone = fields.Str(required=True, validate=validate.Length(min=10, max=15))
    password = fields.Str(required=True)

class UserSchema(Schema):
    """User response schema"""
    user_id = fields.Int()
    email = fields.Email()
    phone = fields.Str()
    first_name = fields.Str()
    last_name = fields.Str()
    full_name = fields.Str()
    gender = fields.Str()
    photo_url = fields.Str()
    preferences = fields.Dict()
    is_verified = fields.Bool()
    is_admin = fields.Bool()
    is_volunteer = fields.Bool()
    created_at = fields.DateTime()
    last_login = fields.DateTime()

class UserListSchema(Schema):
    """User list response schema"""
    users = fields.List(fields.Nested(UserSchema))
    pagination = fields.Dict()

class UserSearchSchema(Schema):
    """User search schema"""
    query = fields.Str(required=True, validate=validate.Length(min=2))
    page = fields.Int(missing=1)
    per_page = fields.Int(missing=20)