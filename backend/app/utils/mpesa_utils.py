"""
M-Pesa Utilities
"""
import base64
import hashlib
import re
from datetime import datetime

class MpesaUtils:
    """Helper functions for M-Pesa integration"""

    @staticmethod
    def format_phone_number(phone: str) -> str:
        """Format phone number to 254XXXXXXXXX format"""
        # Remove any non-digit characters
        phone = re.sub(r'\D', '', phone)
        
        # Format to 254XXXXXXXXX
        if phone.startswith('0'):
            phone = '254' + phone[1:]
        elif phone.startswith('+254'):
            phone = phone[1:]
        elif phone.startswith('254'):
            pass
        else:
            phone = '254' + phone
        
        # Validate length
        if len(phone) != 12:
            return None
        
        return phone

    @staticmethod
    def generate_password(shortcode: str, passkey: str, timestamp: str) -> str:
        """Generate password for STK push"""
        data = f"{shortcode}{passkey}{timestamp}"
        return base64.b64encode(data.encode()).decode('utf-8')

    @staticmethod
    def get_timestamp() -> str:
        """Get timestamp for M-Pesa request"""
        return datetime.now().strftime('%Y%m%d%H%M%S')

    @staticmethod
    def parse_callback_data(callback_data: dict) -> dict:
        """Parse M-Pesa callback data"""
        body = callback_data.get('Body', {})
        stk_callback = body.get('stkCallback', {})
        
        result = {
            'merchant_request_id': stk_callback.get('MerchantRequestID'),
            'checkout_request_id': stk_callback.get('CheckoutRequestID'),
            'result_code': stk_callback.get('ResultCode'),
            'result_desc': stk_callback.get('ResultDesc'),
            'amount': None,
            'mpesa_receipt': None,
            'transaction_date': None,
            'phone_number': None
        }
        
        # Extract metadata if available
        metadata = stk_callback.get('CallbackMetadata', {})
        if metadata:
            items = metadata.get('Item', [])
            for item in items:
                name = item.get('Name')
                value = item.get('Value')
                if name == 'Amount':
                    result['amount'] = value
                elif name == 'MpesaReceiptNumber':
                    result['mpesa_receipt'] = value
                elif name == 'TransactionDate':
                    result['transaction_date'] = value
                elif name == 'PhoneNumber':
                    result['phone_number'] = value
        
        return result

    @staticmethod
    def validate_amount(amount: float) -> bool:
        """Validate M-Pesa amount"""
        return 10 <= amount <= 150000

    @staticmethod
    def generate_transaction_id() -> str:
        """Generate unique transaction ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_part = hashlib.md5(str(timestamp).encode()).hexdigest()[:6]
        return f"TXN{timestamp}{random_part}"

    @staticmethod
    def is_test_mode() -> bool:
        """Check if in test mode"""
        from flask import current_app
        return current_app.config.get('MPESA_ENVIRONMENT', 'sandbox') == 'sandbox'