"""
Test booking flow
"""
import pytest
import json
from datetime import datetime, timedelta
from app import create_app
from app.extensions import db

class TestBookingFlow:
    """Test booking flow"""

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

    def test_create_booking(self, client, test_user, test_volunteer):
        """Test creating a booking"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        # Get volunteer ID
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=test_volunteer.user_id).first()
        
        headers = {'Authorization': f'Bearer {token}'}
        future_time = datetime.utcnow() + timedelta(days=2, hours=2)
        
        data = {
            'volunteer_id': volunteer.volunteer_id,
            'scheduled_start': future_time.isoformat(),
            'session_type': 'initial',
            'session_mode': 'voice'
        }
        
        response = client.post('/api/v1/bookings', json=data, headers=headers)
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'booking' in data['data']

    def test_get_user_bookings(self, client, test_user, test_booking):
        """Test getting user bookings"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.get('/api/v1/bookings/user', headers=headers)
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] == True

    def test_cancel_booking(self, client, test_user, test_booking):
        """Test cancelling a booking"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        response = client.post(f'/api/v1/bookings/{test_booking.booking_id}/cancel', headers=headers)
        assert response.status_code == 200