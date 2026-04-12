"""
Test Auth Controller
"""
import pytest
import json
from unittest.mock import patch, MagicMock
from flask import Flask
from app.controllers.auth_controller import AuthController

class TestAuthController:
    """Test Auth Controller"""

    @pytest.fixture
    def controller(self):
        """Create auth controller instance"""
        return AuthController()

    @pytest.fixture
    def app(self):
        """Create Flask app for testing"""
        app = Flask(__name__)
        app.config['TESTING'] = True
        return app

    @patch('app.services.auth_service.AuthService.register_user')
    def test_register_success(self, mock_register, controller, app):
        """Test successful registration"""
        mock_register.return_value = {
            'success': True,
            'user': {'user_id': 1, 'email': 'test@example.com', 'first_name': 'Test'},
            'tokens': {'access_token': 'token123'}
        }
        
        with app.test_request_context(json={'email': 'test@example.com', 'password': 'Test123!@#', 'first_name': 'Test', 'last_name': 'User'}):
            response = controller.register()
            data = json.loads(response[0].data)
            assert response[1] == 201
            assert data['success'] == True

    @patch('app.services.auth_service.AuthService.register_user')
    def test_register_missing_fields(self, mock_register, controller, app):
        """Test registration with missing fields"""
        with app.test_request_context(json={'email': 'test@example.com'}):
            response = controller.register()
            data = json.loads(response[0].data)
            assert response[1] == 400
            assert 'password' in data['message'].lower()

    @patch('app.services.auth_service.AuthService.login_user')
    def test_login_success(self, mock_login, controller, app):
        """Test successful login"""
        mock_login.return_value = {
            'success': True,
            'user': {'user_id': 1, 'email': 'test@example.com'},
            'tokens': {'access_token': 'token123', 'refresh_token': 'refresh123'}
        }
        
        with app.test_request_context(json={'email': 'test@example.com', 'password': 'Test123!@#'}):
            response = controller.login()
            data = json.loads(response[0].data)
            assert response[1] == 200
            assert data['success'] == True
            assert 'tokens' in data['data']

    @patch('app.services.auth_service.AuthService.login_user')
    def test_login_failure(self, mock_login, controller, app):
        """Test login failure"""
        mock_login.return_value = {
            'success': False,
            'error': 'INVALID_CREDENTIALS',
            'message': 'Invalid email or password'
        }
        
        with app.test_request_context(json={'email': 'test@example.com', 'password': 'wrong'}):
            response = controller.login()
            data = json.loads(response[0].data)
            assert response[1] == 401
            assert data['success'] == False

    @patch('app.services.auth_service.AuthService.verify_email')
    def test_verify_email_success(self, mock_verify, controller, app):
        """Test email verification"""
        mock_verify.return_value = {'success': True, 'message': 'Email verified'}
        
        with app.test_request_context():
            response = controller.verify_email('valid_token')
            data = json.loads(response[0].data)
            assert response[1] == 200
            assert data['success'] == True

    @patch('app.services.auth_service.AuthService.forgot_password')
    def test_forgot_password_success(self, mock_forgot, controller, app):
        """Test forgot password request"""
        mock_forgot.return_value = {'success': True, 'token': 'reset_token'}
        
        with app.test_request_context(json={'email': 'test@example.com'}):
            response = controller.forgot_password()
            data = json.loads(response[0].data)
            assert response[1] == 200
            assert data['success'] == True