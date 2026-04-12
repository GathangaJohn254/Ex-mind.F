"""
Test M-Pesa integration flow
"""
import pytest
import json
from unittest.mock import patch, MagicMock
from app import create_app
from app.extensions import db

class TestMpesaFlow:
    """Test M-Pesa payment flow"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        app = create_app('test')
        with app.test_client() as client:
            with app.app_context():
                db.create_all()
            yield client
            with app.app_context():
                db.drop_all()

    @patch('app.services.mpesa_service.MpesaService._get_access_token')
    def test_stk_push(self, mock_token, client, test_user):
        """Test STK push initiation"""
        mock_token.return_value = 'test_token'
        
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        data = {
            'amount': 100,
            'phone_number': '254708374149'
        }
        
        response = client.post('/api/v1/mpesa/stkpush', json=data, headers=headers)
        assert response.status_code == 200

    def test_mpesa_callback(self, client):
        """Test M-Pesa callback handling"""
        callback_data = {
            "Body": {
                "stkCallback": {
                    "MerchantRequestID": "MERCHANT_123",
                    "CheckoutRequestID": "CHECKOUT_123",
                    "ResultCode": "0",
                    "ResultDesc": "Success",
                    "CallbackMetadata": {
                        "Item": [
                            {"Name": "Amount", "Value": 100},
                            {"Name": "MpesaReceiptNumber", "Value": "TEST123"},
                            {"Name": "PhoneNumber", "Value": "254708374149"}
                        ]
                    }
                }
            }
        }
        
        response = client.post('/api/v1/mpesa/callback', json=callback_data)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['ResultCode'] == 0

    def test_mpesa_callback_failure(self, client):
        """Test M-Pesa callback failure"""
        callback_data = {
            "Body": {
                "stkCallback": {
                    "MerchantRequestID": "MERCHANT_123",
                    "CheckoutRequestID": "CHECKOUT_123",
                    "ResultCode": "1",
                    "ResultDesc": "Failed"
                }
            }
        }
        
        response = client.post('/api/v1/mpesa/callback', json=callback_data)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['ResultCode'] == 1