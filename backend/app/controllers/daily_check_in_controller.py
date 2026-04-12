"""
Daily Check-in Controller - Daily wellness tracking
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from datetime import date, datetime

from app.services.daily_checkin_service import DailyCheckinService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class DailyCheckinController:
    """Daily Check-in controller for wellness tracking"""

    def __init__(self):
        self.service = DailyCheckinService()

    @jwt_required()
    @handle_exceptions
    def create_checkin(self):
        """Create or update daily check-in"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Parse date if provided
        if 'date' in data:
            try:
                checkin_date = datetime.fromisoformat(data['date']).date()
                data['date'] = checkin_date
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.INVALID_DATE,
                    'message': 'Invalid date format'
                }), 400
        
        result = self.service.create_checkin(user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Daily check-in saved',
                'data': {
                    'checkin': result['checkin'],
                    'wellness_score': result['wellness_score']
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
    def get_checkin(self):
        """Get check-in for a specific date"""
        user_id = get_jwt_identity()
        date_str = request.args.get('date')
        
        checkin_date = None
        if date_str:
            try:
                checkin_date = datetime.fromisoformat(date_str).date()
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.INVALID_DATE,
                    'message': 'Invalid date format'
                }), 400
        
        result = self.service.get_checkin(user_id, checkin_date)
        
        return jsonify({
            'success': True,
            'data': result
        }), 200

    @jwt_required()
    @handle_exceptions
    def get_checkin_history(self):
        """Get check-in history"""
        user_id = get_jwt_identity()
        days = request.args.get('days', 30, type=int)
        
        result = self.service.get_checkin_history(user_id, days)
        
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_weekly_summary(self):
        """Get weekly check-in summary"""
        user_id = get_jwt_identity()
        
        result = self.service.get_weekly_summary(user_id)
        
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def send_reminder(self):
        """Send daily check-in reminder"""
        user_id = get_jwt_identity()
        
        result = self.service.send_reminder(user_id)
        
        return jsonify(result), 200