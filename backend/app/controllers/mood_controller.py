"""
Mood Controller - Mood tracking
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from datetime import date, datetime

from app.services.mood_service import MoodService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class MoodController:
    """Mood controller for tracking emotional state"""

    def __init__(self):
        self.service = MoodService()

    @jwt_required()
    @handle_exceptions
    def create_mood(self):
        """Create a mood entry"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'overall_mood' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'overall_mood is required'
            }), 400
        
        result = self.service.create_mood(user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Mood entry saved',
                'data': result['mood']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_mood(self, mood_id):
        """Get specific mood entry"""
        user_id = get_jwt_identity()
        
        result = self.service.get_mood(mood_id, user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['mood']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @handle_exceptions
    def update_mood(self, mood_id):
        """Update mood entry"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.update_mood(mood_id, user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Mood entry updated',
                'data': result['mood']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def delete_mood(self, mood_id):
        """Delete mood entry"""
        user_id = get_jwt_identity()
        
        result = self.service.delete_mood(mood_id, user_id)
        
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

    @jwt_required()
    @handle_exceptions
    def get_mood_history(self):
        """Get mood history"""
        user_id = get_jwt_identity()
        days = request.args.get('days', 30, type=int)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = self.service.get_mood_history(user_id, days, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_mood_trends(self):
        """Get mood trend analysis"""
        user_id = get_jwt_identity()
        days = request.args.get('days', 30, type=int)
        
        result = self.service.get_mood_trends(user_id, days)
        
        return jsonify({
            'success': True,
            'data': result
        }), 200