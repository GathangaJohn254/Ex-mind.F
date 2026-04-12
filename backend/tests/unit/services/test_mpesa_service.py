"""
Test M-Pesa Service
"""
import pytest
from unittest.mock import patch, MagicMock
from app.services.mpesa_service import MpesaService
from app.models.mpesa_transaction import MpesaTransaction

class TestMpesaService:
    """Test M-Pesa Service"""

    @pytest.fixture
    def service(self):
        """Create M-Pesa service instance"""
        return MpesaService()

    @patch('app.services.mpesa_service.MpesaService._get_access_token')
    def test_stk_push_success(self, mock_token, service, test_user):
        """Test STK push initiation"""
        mock_token.return_value = 'test_token'
        
        with patch('requests.post') as mock_post:
            mock_post.return_value.status_code = 200
            mock_post.return_value.json.return_value = {
                'CheckoutRequestID': 'CHECK123',
                'MerchantRequestID': 'MERCH123',
                'ResponseCode': '0',
                'ResponseDescription': 'Success',
                'CustomerMessage': 'Success'
            }
            
            result = service.stk_push('254708374149', 100, 'TEST', 'Donation', test_user.user_id)
            
            assert result['success'] == True
            assert result['checkout_request_id'] == 'CHECK123'

    @patch('app.services.mpesa_service.MpesaService._get_access_token')
    def test_stk_push_failure(self, mock_token, service):
        """Test STK push failure"""
        mock_token.return_value = None
        
        result = service.stk_push('254708374149', 100, 'TEST', 'Donation')
        
        assert result['success'] == False
        assert 'Failed to authenticate' in result['error']

    def test_process_callback_success(self, service, test_mpesa_transaction):
        """Test processing successful callback"""
        callback_data = {
            'Body': {
                'stkCallback': {
                    'CheckoutRequestID': test_mpesa_transaction.checkout_request_id,
                    'ResultCode': '0',
                    'ResultDesc': 'Success',
                    'CallbackMetadata': {
                        'Item': [
                            {'Name': 'Amount', 'Value': 100},
                            {'Name': 'MpesaReceiptNumber', 'Value': 'REC123'}
                        ]
                    }
                }
            }
        }
        
        result = service.process_callback(callback_data)
        
        assert result['success'] == True
        assert result['mpesa_receipt'] == 'REC123'

    def test_process_callback_failure(self, service, test_mpesa_transaction):
        """Test processing failed callback"""
        callback_data = {
            'Body': {
                'stkCallback': {
                    'CheckoutRequestID': test_mpesa_transaction.checkout_request_id,
                    'ResultCode': '1',
                    'ResultDesc': 'Failed'
                }
            }
        }
        
        result = service.process_callback(callback_data)
        
        assert result['success'] == False
        assert result['error'] == 'Failed'

    def test_format_phone_number(self, service):
        """Test phone number formatting"""
        assert service._format_phone('0712345678') == '254712345678'
        assert service._format_phone('254712345678') == '254712345678'
        assert service._format_phone('+254712345678') == '254712345678'