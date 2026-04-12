"""
User Controller - User profile management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.user_service import UserService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class UserController:
    """User controller for profile management"""

    def __init__(self):
        self.service = UserService()

    @jwt_required()
    @handle_exceptions
    def get_profile(self):
        """Get user profile"""
        user_id = get_jwt_identity()
        
        result = self.service.get_user_by_id(user_id)
        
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

    @jwt_required()
    @handle_exceptions
    def update_profile(self):
        """Update user profile"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.update_profile(user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Profile updated',
                'data': {
                    'user': result['user'],
                    'profile': result['profile']
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def change_email(self):
        """Change user email"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'new_email' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'new_email is required'
            }), 400
        
        if 'password' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'password is required'
            }), 400
        
        result = self.service.change_email(user_id, data['new_email'], data['password'])
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'data': {'email': result['email']}
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def change_phone(self):
        """Change user phone number"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'new_phone' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'new_phone is required'
            }), 400
        
        if 'password' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'password is required'
            }), 400
        
        result = self.service.change_phone(user_id, data['new_phone'], data['password'])
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'data': {'phone': result['phone']}
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_stats(self):
        """Get user statistics"""
        user_id = get_jwt_identity()
        
        result = self.service.get_user_stats(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['stats']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def delete_account(self):
        """Delete user account"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'password' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'password is required'
            }), 400
        
        result = self.service.delete_account(user_id, data['password'])
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400