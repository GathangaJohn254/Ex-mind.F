"""
Volunteer Controller - Volunteer management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.volunteer_service import VolunteerService
from app.utils.decorators import handle_exceptions, volunteer_required
from app.constants.error_codes import ErrorCodes

class VolunteerController:
    """Volunteer controller for volunteer operations"""

    def __init__(self):
        self.service = VolunteerService()

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def get_profile(self):
        """Get volunteer profile"""
        user_id = get_jwt_identity()
        
        result = self.service.get_volunteer_profile(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['volunteer']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def update_availability(self):
        """Update volunteer availability"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.update_availability(user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'data': result['availability']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def update_status(self):
        """Update volunteer online status"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'is_online' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'is_online is required'
            }), 400
        
        result = self.service.update_status(user_id, data['is_online'])
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'data': {'is_online': result['is_online']}
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def get_dashboard(self):
        """Get volunteer dashboard"""
        user_id = get_jwt_identity()
        
        result = self.service.get_dashboard(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def get_sessions(self):
        """Get volunteer sessions"""
        user_id = get_jwt_identity()
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = self.service.get_volunteer_sessions(user_id, status, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def get_session(self, session_id):
        """Get session details"""
        user_id = get_jwt_identity()
        
        result = self.service.get_session_details(user_id, session_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def add_session_notes(self, session_id):
        """Add notes to session"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'notes' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'notes is required'
            }), 400
        
        result = self.service.add_session_notes(
            user_id=user_id,
            session_id=session_id,
            notes=data['notes'],
            is_private=data.get('is_private', False)
        )
        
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
    @volunteer_required
    @handle_exceptions
    def complete_session(self, session_id):
        """Mark session as completed"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.complete_session(
            user_id=user_id,
            session_id=session_id,
            rating=data.get('rating'),
            feedback=data.get('feedback')
        )
        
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
    @volunteer_required
    @handle_exceptions
    def get_stats(self):
        """Get volunteer statistics"""
        user_id = get_jwt_identity()
        period = request.args.get('period', 'week')
        
        result = self.service.get_volunteer_stats(user_id, period)
        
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