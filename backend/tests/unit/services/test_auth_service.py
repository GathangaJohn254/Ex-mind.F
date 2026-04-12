"""
Test Auth Service
"""
import pytest
from unittest.mock import patch, MagicMock
from app.services.auth_service import AuthService
from app.models.user import User

class TestAuthService:
    """Test Auth Service"""

    @pytest.fixture
    def service(self):
        """Create auth service instance"""
        return AuthService()

    @patch('app.services.auth_service.validate_email')
    @patch('app.services.auth_service.validate_password')
    def test_register_user_success(self, mock_validate_pwd, mock_validate_email, service, db_session):
        """Test successful user registration"""
        mock_validate_email.return_value = (True, 'test@example.com')
        mock_validate_pwd.return_value = (True, [])
        
        data = {
            'email': 'test@example.com',
            'password': 'Test123!@#',
            'first_name': 'Test',
            'last_name': 'User'
        }
        
        result = service.register_user(data)
        
        assert result['success'] == True
        assert 'user' in result
        assert 'tokens' in result

    def test_register_user_invalid_email(self, service):
        """Test registration with invalid email"""
        data = {
            'email': 'invalid',
            'password': 'Test123!@#',
            'first_name': 'Test',
            'last_name': 'User'
        }
        
        result = service.register_user(data)
        
        assert result['success'] == False
        assert result['error'] == 'INVALID_EMAIL'

    def test_register_user_weak_password(self, service):
        """Test registration with weak password"""
        data = {
            'email': 'test@example.com',
            'password': 'weak',
            'first_name': 'Test',
            'last_name': 'User'
        }
        
        result = service.register_user(data)
        
        assert result['success'] == False
        assert result['error'] == 'INVALID_PASSWORD'

    def test_login_user_success(self, service, test_user):
        """Test successful login"""
        result = service.login_user('test@example.com', 'Test123!@#')
        
        assert result['success'] == True
        assert 'user' in result
        assert 'tokens' in result

    def test_login_user_invalid_credentials(self, service, test_user):
        """Test login with invalid credentials"""
        result = service.login_user('test@example.com', 'wrongpassword')
        
        assert result['success'] == False
        assert result['error'] == 'INVALID_CREDENTIALS'

    def test_login_user_inactive(self, service, test_user):
        """Test login with inactive user"""
        test_user.is_active = False
        db_session.commit()
        
        result = service.login_user('test@example.com', 'Test123!@#')
        
        assert result['success'] == False
        assert result['error'] == 'ACCOUNT_LOCKED'

    def test_change_password_success(self, service, test_user):
        """Test successful password change"""
        result = service.change_password(test_user.user_id, 'Test123!@#', 'NewPass123!@#')
        
        assert result['success'] == True
        assert test_user.check_password('NewPass123!@#') == True

    def test_change_password_wrong_current(self, service, test_user):
        """Test password change with wrong current password"""
        result = service.change_password(test_user.user_id, 'wrong', 'NewPass123!@#')
        
        assert result['success'] == False
        assert result['error'] == 'INVALID_CREDENTIALS'