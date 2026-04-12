"""
Test API endpoints
"""
import pytest
import json
from app import create_app
from app.extensions import db

class TestAPIEndpoints:
    """Test API endpoints"""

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

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'

    def test_register(self, client):
        """Test user registration"""
        data = {
            'email': 'newuser@example.com',
            'password': 'Test123!@#',
            'first_name': 'New',
            'last_name': 'User'
        }
        response = client.post('/api/v1/auth/register', json=data)
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'user' in data['data']

    def test_login(self, client, test_user):
        """Test user login"""
        data = {
            'email': 'test@example.com',
            'password': 'Test123!@#'
        }
        response = client.post('/api/v1/auth/login', json=data)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'tokens' in data['data']

    def test_get_profile_unauthorized(self, client):
        """Test get profile without authentication"""
        response = client.get('/api/v1/users/profile')
        assert response.status_code == 401

    def test_create_donation(self, client, test_user):
        """Test create donation"""
        # Login first
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        # Create donation
        headers = {'Authorization': f'Bearer {token}'}
        donation_data = {
            'amount': 500,
            'payment_method': 'mpesa',
            'phone_number': '254708374149'
        }
        response = client.post('/api/v1/donations', json=donation_data, headers=headers)
        assert response.status_code in [200, 201]