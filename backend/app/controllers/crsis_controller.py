"""
Crisis Controller - Crisis management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.crisis_detection_service import CrisisDetectionService
from app.services.notification_service import NotificationService
from app.utils.decorators import handle_exceptions, volunteer_required
from app.constants.error_codes import ErrorCodes

class CrisisController:
    """Crisis controller for managing crisis alerts"""

    def __init__(self):
        self.service = CrisisDetectionService()
        self.notification_service = NotificationService()

    @jwt_required()
    @handle_exceptions
    def detect_crisis(self):
        """Detect crisis from user message"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'message' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'message is required'
            }), 400
        
        result = self.service.detect(data['message'])
        
        # If crisis detected, create alert
        if result.get('is_crisis'):
            alert = self.service.create_alert(
                user_id=user_id,
                source='chat',
                risk_score=result['risk_score'],
                context={
                    'message': data['message'],
                    'conversation_id': data.get('conversation_id'),
                    'analysis': result
                }
            )
            result['alert_id'] = alert.get('alert_id')
        
        return jsonify({
            'success': True,
            'data': result
        }), 200

    @jwt_required()
    @handle_exceptions
    def get_alerts(self):
        """Get user's crisis alerts"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = self.service.get_user_alerts(user_id, page, per_page)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['alerts'],
                'pagination': result['pagination']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_alert(self, alert_id):
        """Get specific crisis alert"""
        user_id = get_jwt_identity()
        
        result = self.service.get_alert(alert_id, user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['alert']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @handle_exceptions
    def escalate_alert(self, alert_id):
        """Escalate crisis alert to volunteer"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.escalate_alert(
            alert_id=alert_id,
            user_id=user_id,
            volunteer_id=data.get('volunteer_id'),
            notes=data.get('notes')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Alert escalated to volunteer',
                'data': result['alert']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def resolve_alert(self, alert_id):
        """Mark crisis alert as resolved"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.resolve_alert(
            alert_id=alert_id,
            user_id=user_id,
            notes=data.get('resolution_notes'),
            outcome=data.get('outcome', 'resolved')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Alert marked as resolved'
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
    def get_volunteer_alerts(self):
        """Get alerts assigned to volunteer"""
        user_id = get_jwt_identity()
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # Get volunteer by user_id
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()
        if not volunteer:
            return jsonify({
                'success': False,
                'error': ErrorCodes.NOT_FOUND,
                'message': 'Volunteer profile not found'
            }), 404
        
        result = self.service.get_volunteer_alerts(volunteer.volunteer_id, status, page, per_page)
        
        return jsonify({
            'success': True,
            'data': result['alerts'],
            'pagination': result['pagination']
        }), 200

    @jwt_required()
    @volunteer_required
    @handle_exceptions
    def accept_alert(self, alert_id):
        """Accept a crisis alert assignment"""
        user_id = get_jwt_identity()
        
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()
        if not volunteer:
            return jsonify({
                'success': False,
                'error': ErrorCodes.NOT_FOUND,
                'message': 'Volunteer profile not found'
            }), 404
        
        result = self.service.accept_alert(alert_id, volunteer.volunteer_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Alert accepted',
                'data': result['alert']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_safety_plan(self):
        """Get user's safety plan"""
        user_id = get_jwt_identity()
        
        result = self.service.get_safety_plan(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['safety_plan']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @handle_exceptions
    def create_safety_plan(self):
        """Create or update safety plan"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.create_safety_plan(user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Safety plan saved',
                'data': result['safety_plan']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_emergency_contacts(self):
        """Get emergency contacts"""
        user_id = get_jwt_identity()
        
        from app.models.profile import Profile
        profile = Profile.query.filter_by(user_id=user_id).first()
        
        if profile:
            contacts = {
                'emergency_contact_name': profile.emergency_contact_name,
                'emergency_contact_phone': profile.emergency_contact_phone,
                'emergency_contact_relation': profile.emergency_contact_relation
            }
        else:
            contacts = {}
        
        return jsonify({
            'success': True,
            'data': contacts
        }), 200

    @jwt_required()
    @handle_exceptions
    def add_emergency_contact(self):
        """Add emergency contact"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        from app.models.profile import Profile
        profile = Profile.query.filter_by(user_id=user_id).first()
        
        if not profile:
            profile = Profile(user_id=user_id)
            from app.extensions import db
            db.session.add(profile)
        
        profile.emergency_contact_name = data.get('name')
        profile.emergency_contact_phone = data.get('phone')
        profile.emergency_contact_relation = data.get('relation')
        
        from app.extensions import db
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Emergency contact saved'
        }), 200