"""
Donation Schemas - Validation for donation requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class DonationCreateSchema(Schema):
    """Donation creation request schema"""
    amount = fields.Decimal(required=True, places=2, validate=validate.Range(min=10, max=150000))
    currency = fields.Str(missing='KES', validate=validate.OneOf(['KES', 'USD', 'EUR', 'GBP']))
    donation_type = fields.Str(missing='one-time', validate=validate.OneOf(['one-time', 'monthly', 'annual']))
    purpose = fields.Str(missing='general', validate=validate.OneOf(['general', 'crisis_support', 'operations', 'development']))
    is_anonymous = fields.Bool(missing=False)
    display_name = fields.Str(validate=validate.Length(max=100))
    payment_method = fields.Str(missing='mpesa', validate=validate.OneOf(['mpesa', 'card', 'bank']))
    phone_number = fields.Str(validate=validate.Length(min=10, max=15))
    
    @validates_schema
    def validate_phone_for_mpesa(self, data, **kwargs):
        """Validate phone number for M-Pesa payments"""
        if data.get('payment_method') == 'mpesa' and not data.get('phone_number'):
            raise ValidationError('Phone number is required for M-Pesa payments', field_name='phone_number')

class DonationSchema(Schema):
    """Donation response schema"""
    donation_id = fields.Int()
    donation_reference = fields.Str()
    amount = fields.Decimal(places=2)
    currency = fields.Str()
    donation_type = fields.Str()
    purpose = fields.Str()
    payment_status = fields.Str()
    payment_reference = fields.Str()
    mpesa_receipt = fields.Str()
    receipt_number = fields.Str()
    is_anonymous = fields.Bool()
    display_name = fields.Str()
    created_at = fields.DateTime()
    completed_at = fields.DateTime()

class DonationStatsSchema(Schema):
    """Donation statistics schema"""
    total_amount = fields.Float()
    total_donations = fields.Int()
    average_amount = fields.Float()
    max_amount = fields.Float()
    min_amount = fields.Float()
    donation_count = fields.Int()
    recent_donations = fields.List(fields.Dict())

class DonationExportSchema(Schema):
    """Donation export request schema"""
    start_date = fields.Date()
    end_date = fields.Date()
    format = fields.Str(missing='csv', validate=validate.OneOf(['csv', 'json', 'excel']))
    
    @validates_schema
    def validate_date_range(self, data, **kwargs):
        """Validate date range"""
        if data.get('start_date') and data.get('end_date'):
            if data['start_date'] > data['end_date']:
                raise ValidationError('Start date must be before end date')