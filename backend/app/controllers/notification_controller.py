"""
Notification Controller - Notification management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.notification_service import NotificationService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class NotificationController:
    """Notification controller for managing user notifications"""

    def __init__(self):
        self.service = NotificationService()

    @jwt_required()
    @handle_exceptions
    def get_notifications(self):
        """Get user's notifications"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        
        result = self.service.get_user_notifications(user_id, page, per_page, unread_only)
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def mark_read(self):
        """Mark notifications as read"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'notification_ids' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'notification_ids is required'
            }), 400
        
        result = self.service.mark_as_read(user_id, data['notification_ids'])
        
        return jsonify({
            'success': True,
            'message': f'Marked {result["marked"]} notifications as read'
        }), 200

    @jwt_required()
    @handle_exceptions
    def mark_all_read(self):
        """Mark all notifications as read"""
        user_id = get_jwt_identity()
        
        result = self.service.mark_all_as_read(user_id)
        
        return jsonify({
            'success': True,
            'message': f'Marked {result["marked"]} notifications as read'
        }), 200

    @jwt_required()
    @handle_exceptions
    def get_unread_count(self):
        """Get unread notifications count"""
        user_id = get_jwt_identity()
        
        result = self.service.get_unread_count(user_id)
        
        return jsonify({
            'success': True,
            'data': {
                'unread_count': result['count']
            }
        }), 200

    @jwt_required()
    @handle_exceptions
    def delete_notification(self, notification_id):
        """Delete a notification"""
        user_id = get_jwt_identity()
        
        result = self.service.delete_notification(notification_id, user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Notification deleted'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @handle_exceptions
    def get_preferences(self):
        """Get notification preferences"""
        user_id = get_jwt_identity()
        
        from app.models.user_preference import UserPreference
        prefs = UserPreference.query.filter_by(user_id=user_id).first()
        
        if prefs:
            preferences = prefs.notifications
        else:
            preferences = {
                'email': {},
                'sms': {},
                'push': {},
                'quiet_hours': {'enabled': False}
            }
        
        return jsonify({
            'success': True,
            'data': preferences
        }), 200

    @jwt_required()
    @handle_exceptions
    def update_preferences(self):
        """Update notification preferences"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        from app.models.user_preference import UserPreference
        prefs = UserPreference.query.filter_by(user_id=user_id).first()
        
        if not prefs:
            prefs = UserPreference(user_id=user_id)
            from app.extensions import db
            db.session.add(prefs)
        
        # Update notification preferences
        if 'email' in data:
            prefs.notifications['email'] = {**prefs.notifications.get('email', {}), **data['email']}
        if 'sms' in data:
            prefs.notifications['sms'] = {**prefs.notifications.get('sms', {}), **data['sms']}
        if 'push' in data:
            prefs.notifications['push'] = {**prefs.notifications.get('push', {}), **data['push']}
        if 'quiet_hours' in data:
            prefs.notifications['quiet_hours'] = data['quiet_hours']
        
        from app.extensions import db
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Preferences updated',
            'data': prefs.notifications
        }), 200