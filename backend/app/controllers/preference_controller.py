"""
Preference Controller - User preferences management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.user_service import UserService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class PreferenceController:
    """Preference controller for user settings"""

    def __init__(self):
        self.service = UserService()

    @jwt_required()
    @handle_exceptions
    def get_preferences(self):
        """Get user preferences"""
        user_id = get_jwt_identity()
        
        from app.models.user_preference import UserPreference
        prefs = UserPreference.query.filter_by(user_id=user_id).first()
        
        if not prefs:
            prefs = UserPreference(user_id=user_id)
            from app.extensions import db
            db.session.add(prefs)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'data': prefs.to_dict()
        }), 200

    @jwt_required()
    @handle_exceptions
    def update_preferences(self):
        """Update user preferences"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.update_preferences(user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Preferences updated',
                'data': result['preferences']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def reset_preferences(self):
        """Reset preferences to defaults"""
        user_id = get_jwt_identity()
        
        from app.models.user_preference import UserPreference
        prefs = UserPreference.query.filter_by(user_id=user_id).first()
        
        if prefs:
            prefs.reset_to_defaults()
        
        return jsonify({
            'success': True,
            'message': 'Preferences reset to defaults'
        }), 200