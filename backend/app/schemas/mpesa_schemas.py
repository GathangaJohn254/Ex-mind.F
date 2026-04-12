"""
M-Pesa Schemas - Validation for M-Pesa requests and callbacks
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError
import re

class MpesaSTKSchema(Schema):
    """M-Pesa STK Push request schema"""
    amount = fields.Decimal(required=True, places=2, validate=validate.Range(min=10, max=150000))
    phone_number = fields.Str(required=True, validate=validate.Length(min=10, max=15))
    account_reference = fields.Str(missing='EX-MIND', validate=validate.Length(max=12))
    transaction_desc = fields.Str(missing='Donation', validate=validate.Length(max=13))
    donation_id = fields.Int()
    
    @validates_schema
    def validate_phone_format(self, data, **kwargs):
        """Validate Kenyan phone number format"""
        phone = data.get('phone_number', '')
        # Remove any non-digit characters
        phone_digits = re.sub(r'\D', '', phone)
        # Kenyan formats: 07XXXXXXXX, 2547XXXXXXXX, +2547XXXXXXXX
        if not (len(phone_digits) == 9 and phone_digits.startswith('7') or
                len(phone_digits) == 10 and phone_digits.startswith('07') or
                len(phone_digits) == 12 and phone_digits.startswith('254')):
            raise ValidationError('Invalid Kenyan phone number format', field_name='phone_number')

class MpesaCallbackSchema(Schema):
    """M-Pesa Callback request schema"""
    Body = fields.Dict(required=True)
    
    class STKCallback(Schema):
        """STK Callback structure"""
        MerchantRequestID = fields.Str()
        CheckoutRequestID = fields.Str()
        ResultCode = fields.Str()
        ResultDesc = fields.Str()
        CallbackMetadata = fields.Dict()
    
    @validates_schema
    def validate_callback_structure(self, data, **kwargs):
        """Validate callback structure"""
        body = data.get('Body', {})
        if 'stkCallback' not in body:
            raise ValidationError('Invalid callback structure: missing stkCallback')

class MpesaB2CSchema(Schema):
    """M-Pesa B2C request schema"""
    phone_number = fields.Str(required=True)
    amount = fields.Decimal(required=True, places=2, validate=validate.Range(min=10, max=150000))
   