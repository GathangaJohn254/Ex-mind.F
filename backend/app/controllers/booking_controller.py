"""
Booking Controller - Booking management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from datetime import datetime

from app.services.booking_service import BookingService
from app.utils.decorators import handle_exceptions, volunteer_required
from app.utils.validators import validate_date
from app.constants.error_codes import ErrorCodes

class BookingController:
    """Booking controller for session management"""

    def __init__(self):
        self.service = BookingService()

    @jwt_required()
    @handle_exceptions
    def create_booking(self):
        """Create a new booking"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        if 'volunteer_id' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'volunteer_id is required'
            }), 400
        
        if 'scheduled_start' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'scheduled_start is required'
            }), 400
        
        # Parse datetime
        try:
            scheduled_start = datetime.fromisoformat(data['scheduled_start'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_DATE,
                'message': 'Invalid date format. Use ISO format'
            }), 400
        
        result = self.service.create_booking(
            user_id=user_id,
            volunteer_id=data['volunteer_id'],
            scheduled_start=scheduled_start,
            duration_minutes=data.get('duration_minutes', 30),
            session_type=data.get('session_type', 'initial'),
            session_mode=data.get('session_mode', 'voice'),
            topics=data.get('topics')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Booking created successfully',
                'data': result['booking']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def confirm_booking(self, booking_id):
        """Confirm a booking (volunteer only)"""
        user_id = get_jwt_identity()
        
        # Get volunteer by user_id
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()
        if not volunteer:
            return jsonify({
                'success': False,
                'error': ErrorCodes.NOT_FOUND,
                'message': 'Volunteer profile not found'
            }), 404
        
        result = self.service.confirm_booking(booking_id, volunteer.volunteer_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Booking confirmed',
                'data': result['booking']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def cancel_booking(self, booking_id):
        """Cancel a booking"""
        user_id = get_jwt_identity()
        data = request.get_json()
        reason = data.get('reason') if data else None
        
        result = self.service.cancel_booking(booking_id, user_id, reason)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Booking cancelled'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def reschedule_booking(self, booking_id):
        """Reschedule a booking"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'new_start' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'new_start is required'
            }), 400
        
        try:
            new_start = datetime.fromisoformat(data['new_start'].replace('Z', '+00:00'))
        except ValueError:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_DATE,
                'message': 'Invalid date format'
            }), 400
        
        result = self.service.reschedule_booking(
            booking_id=booking_id,
            user_id=user_id,
            new_start=new_start,
            new_duration=data.get('duration_minutes')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Booking rescheduled',
                'data': result['booking']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_user_bookings(self):
        """Get user's bookings"""
        user_id = get_jwt_identity()
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = self.service.get_user_bookings(user_id, status, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def get_volunteer_bookings(self):
        """Get volunteer's bookings"""
        user_id = get_jwt_identity()
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()
        if not volunteer:
            return jsonify({
                'success': False,
                'error': ErrorCodes.NOT_FOUND,
                'message': 'Volunteer profile not found'
            }), 404
        
        result = self.service.get_volunteer_bookings(volunteer.volunteer_id, status, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_available_slots(self, volunteer_id):
        """Get available time slots for a volunteer"""
        date_str = request.args.get('date')
        
        if not date_str:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Date is required'
            }), 400
        
        try:
            date = datetime.fromisoformat(date_str)
        except ValueError:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_DATE,
                'message': 'Invalid date format'
            }), 400
        
        duration = request.args.get('duration', 30, type=int)
        slots = self.service.get_available_slots(volunteer_id, date, duration)
        
        return jsonify({
            'success': True,
            'data': slots
        }), 200