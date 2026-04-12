"""
Auth Schemas - Validation for authentication requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError
import re

class RegisterSchema(Schema):
    """Registration request schema"""
    email = fields.Email(required=True, error_messages={'required': 'Email is required'})
    password = fields.Str(required=True, validate=validate.Length(min=8), error_messages={'required': 'Password is required'})
    first_name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    last_name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    phone = fields.Str(validate=validate.Length(max=20))
    date_of_birth = fields.Date()
    gender = fields.Str(validate=validate.OneOf(['male', 'female', 'other', 'prefer_not_to_say']))
    
    @validates_schema
    def validate_password_strength(self, data, **kwargs):
        """Validate password strength"""
        password = data.get('password', '')
        if not re.search(r'[A-Z]', password):
            raise ValidationError('Password must contain at least one uppercase letter', field_name='password')
        if not re.search(r'[a-z]', password):
            raise ValidationError('Password must contain at least one lowercase letter', field_name='password')
        if not re.search(r'\d', password):
            raise ValidationError('Password must contain at least one number', field_name='password')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError('Password must contain at least one special character', field_name='password')

class LoginSchema(Schema):
    """Login request schema"""
    email = fields.Email(required=True)
    password = fields.Str(required=True)

class PasswordResetRequestSchema(Schema):
    """Password reset request schema"""
    email = fields.Email(required=True)

class PasswordResetSchema(Schema):
    """Password reset schema"""
    token = fields.Str(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=8))
    
    @validates_schema
    def validate_password_strength(self, data, **kwargs):
        """Validate new password strength"""
        password = data.get('password', '')
        if not re.search(r'[A-Z]', password):
            raise ValidationError('Password must contain at least one uppercase letter', field_name='password')
        if not re.search(r'[a-z]', password):
            raise ValidationError('Password must contain at least one lowercase letter', field_name='password')
        if not re.search(r'\d', password):
            raise ValidationError('Password must contain at least one number', field_name='password')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise ValidationError('Password must contain at least one special character', field_name='password')

class ChangePasswordSchema(Schema):
    """Change password schema"""
    current_password = fields.Str(required=True)
    new_password = fields.Str(required=True, validate=validate.Length(min=8))
    
    @validates_schema
    def validate_password_strength(self, data, **kwargs):
        """Validate new password strength"""
        new_password = data.get('new_password', '')
        if not re.search(r'[A-Z]', new_password):
            raise ValidationError('Password must contain at least one uppercase letter', field_name='new_password')
        if not re.search(r'[a-z]', new_password):
            raise ValidationError('Password must contain at least one lowercase letter', field_name='new_password')
        if not re.search(r'\d', new_password):
            raise ValidationError('Password must contain at least one number', field_name='new_password')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', new_password):
            raise ValidationError('Password must contain at least one special character', field_name='new_password')

class RefreshTokenSchema(Schema):
    """Refresh token schema"""
    refresh_token = fields.Str(required=True)

class AuthSchema(Schema):
    """Combined auth schema"""
    access_token = fields.Str()
    refresh_token = fields.Str()
    user = fields.Dict()
    token_type = fields.Str(default='Bearer')
    expires_in = fields.Int()