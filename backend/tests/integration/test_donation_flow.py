"""
Test donation flow
"""
import pytest
import json
from app import create_app
from app.extensions import db
from app.constants.payment_status import PaymentStatus

class TestDonationFlow:
    """Test donation flow"""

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

    def test_create_donation_mpesa(self, client, test_user):
        """Test creating donation with M-Pesa"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        data = {
            'amount': 500,
            'payment_method': 'mpesa',
            'phone_number': '254708374149'
        }
        
        response = client.post('/api/v1/donations', json=data, headers=headers)
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'donation' in data['data']

    def test_get_user_donations(self, client, test_user, test_donations):
        """Test getting user donations"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.get('/api/v1/donations', headers=headers)
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'data' in data

    def test_get_donation_stats(self, client, test_donations):
        """Test getting donation statistics"""
        response = client.get('/api/v1/donations/stats')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'total_amount' in data['data']

    def test_get_donation_receipt(self, client, test_donation, test_user):
        """Test getting donation receipt"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.get(f'/api/v1/donations/{test_donation.donation_id}/receipt', headers=headers)
        assert response.status_code == 200