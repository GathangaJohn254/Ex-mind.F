"""
Test notifications
"""
import pytest
import json
from unittest.mock import patch, MagicMock
from app import create_app
from app.extensions import db

class TestNotifications:
    """Test notification endpoints"""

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

    def test_get_notifications(self, client, test_user):
        """Test getting notifications"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.get('/api/v1/notifications', headers=headers)
        assert response.status_code == 200

    def test_get_unread_count(self, client, test_user):
        """Test getting unread count"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.get('/api/v1/notifications/unread-count', headers=headers)
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'unread_count' in data['data']

    def test_get_preferences(self, client, test_user):
        """Test getting notification preferences"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.get('/api/v1/notifications/preferences', headers=headers)
        assert response.status_code == 200

    def test_update_preferences(self, client, test_user):
        """Test updating notification preferences"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        data = {
            'push': {
                'daily_checkin': False,
                'crisis_alert': True
            }
        }
        
        response = client.put('/api/v1/notifications/preferences', json=data, headers=headers)
        assert response.status_code == 200