"""
Authentication Controller
"""
from flask import request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    get_jwt_identity, jwt_required, get_jwt
)
from datetime import datetime, timedelta
import secrets

from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.utils.decorators import handle_exceptions, rate_limit
from app.constants.error_codes import ErrorCodes
from app.constants.messages import Messages
from app.utils.logger import get_logger

logger = get_logger(__name__)

class AuthController:
    """Authentication controller handling user auth operations"""

    def __init__(self):
        self.auth_service = AuthService()
        self.email_service = EmailService()

    @handle_exceptions
    @rate_limit(limit=10, period=3600)
    def register(self):
        """Register a new user"""
        data = request.get_json()

        # Validate required fields
        required_fields = ['email', 'password', 'first_name', 'last_name']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.MISSING_FIELD,
                    'message': f'{field} is required'
                }), 400

        # Create user
        result = self.auth_service.register_user(data)

        if result['success']:
            # Send welcome email
            self.email_service.send_welcome_email.delay(
                result['user']['user_id'],
                result['user']['email'],
                result['user']['first_name']
            )

            return jsonify({
                'success': True,
                'message': Messages.REGISTER_SUCCESS,
                'data': {
                    'user': result['user'],
                    'tokens': result['tokens']
                }
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), result.get('status_code', 400)

    @handle_exceptions
    @rate_limit(limit=20, period=3600)
    def login(self):
        """Login user"""
        data = request.get_json()

        if not data or 'email' not in data or 'password' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Email and password are required'
            }), 400

        result = self.auth_service.login_user(data['email'], data['password'])

        if result['success']:
            return jsonify({
                'success': True,
                'message': Messages.LOGIN_SUCCESS,
                'data': {
                    'user': result['user'],
                    'tokens': result['tokens']
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), result.get('status_code', 401)

    @handle_exceptions
    @jwt_required(refresh=True)
    def refresh_token(self):
        """Refresh access token"""
        identity = get_jwt_identity()
        access_token = create_access_token(identity=identity)

        return jsonify({
            'success': True,
            'data': {
                'access_token': access_token,
                'token_type': 'Bearer',
                'expires_in': 900
            }
        }), 200

    @handle_exceptions
    @jwt_required()
    def logout(self):
        """Logout user (blacklist token)"""
        jti = get_jwt()['jti']
        self.auth_service.blacklist_token(jti)

        return jsonify({
            'success': True,
            'message': Messages.LOGOUT_SUCCESS
        }), 200

    @handle_exceptions
    def verify_email(self, token):
        """Verify user email with token"""
        result = self.auth_service.verify_email(token)

        if result['success']:
            return jsonify({
                'success': True,
                'message': Messages.EMAIL_VERIFIED
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @handle_exceptions
    @rate_limit(limit=3, period=3600)
    def resend_verification(self):
        """Resend verification email"""
        data = request.get_json()

        if not data or 'email' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Email is required'
            }), 400

        result = self.auth_service.resend_verification(data['email'])

        if result['success']:
            return jsonify({
                'success': True,
                'message': Messages.PASSWORD_RESET_SENT
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @handle_exceptions
    @rate_limit(limit=3, period=3600)
    def forgot_password(self):
        """Request password reset"""
        data = request.get_json()

        if not data or 'email' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Email is required'
            }), 400

        result = self.auth_service.forgot_password(data['email'])

        if result['success']:
            # Send reset email
            self.email_service.send_password_reset_email.delay(
                data['email'],
                result['token']
            )

            return jsonify({
                'success': True,
                'message': Messages.PASSWORD_RESET_SENT
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @handle_exceptions
    def reset_password(self):
        """Reset password with token"""
        data = request.get_json()

        if not data or 'token' not in data or 'password' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Token and password are required'
            }), 400

        result = self.auth_service.reset_password(data['token'], data['password'])

        if result['success']:
            return jsonify({
                'success': True,
                'message': Messages.PASSWORD_RESET_SUCCESS
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @handle_exceptions
    @jwt_required()
    def change_password(self):
        """Change password for authenticated user"""
        user_id = get_jwt_identity()
        data = request.get_json()

        if not data or 'current_password' not in data or 'new_password' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Current password and new password are required'
            }), 400

        result = self.auth_service.change_password(
            user_id,
            data['current_password'],
            data['new_password']
        )

        if result['success']:
            return jsonify({
                'success': True,
                'message': Messages.PASSWORD_RESET_SUCCESS
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @handle_exceptions
    @jwt_required()
    def get_current_user(self):
        """Get current authenticated user"""
        user_id = get_jwt_identity()
        result = self.auth_service.get_user_by_id(user_id)

        if result['success']:
            return jsonify({
                'success': True,
                'data': result['user']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404