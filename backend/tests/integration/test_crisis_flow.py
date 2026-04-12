"""
Test crisis flow
"""
import pytest
import json
from app import create_app
from app.extensions import db

class TestCrisisFlow:
    """Test crisis detection and escalation flow"""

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

    def test_crisis_detection(self, client, test_user):
        """Test crisis detection endpoint"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        data = {'message': 'I want to kill myself'}
        
        response = client.post('/api/v1/crisis/detect', json=data, headers=headers)
        assert response.status_code == 200
        
        result = json.loads(response.data)
        assert result['success'] == True
        assert result['data']['is_crisis'] == True

    def test_crisis_alert_creation(self, client, test_user):
        """Test crisis alert creation"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        data = {'message': 'I feel hopeless and worthless'}
        
        response = client.post('/api/v1/crisis/detect', json=data, headers=headers)
        assert response.status_code == 200
        
        result = json.loads(response.data)
        assert result['data']['is_crisis'] == True

    def test_get_crisis_alerts(self, client, test_user):
        """Test getting crisis alerts"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.get('/api/v1/crisis/alerts', headers=headers)
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True

    def test_create_safety_plan(self, client, test_user):
        """Test creating safety plan"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        data = {
            'warning_signs': ['feeling hopeless', 'withdrawing from others'],
            'coping_strategies': ['deep breathing', 'call a friend'],
            'social_contacts': [{'name': 'John', 'phone': '254712345678', 'relation': 'friend'}],
            'professional_contacts': [{'name': 'Dr. Smith', 'phone': '254723456789', 'relation': 'therapist'}],
            'safe_environments': ['home', 'park'],
            'reason_to_live': ['family', 'work']
        }
        
        response = client.post('/api/v1/crisis/safety-plan', json=data, headers=headers)
        assert response.status_code == 200