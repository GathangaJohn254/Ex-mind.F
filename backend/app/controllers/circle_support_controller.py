"""
Circle Support Controller - Support circle management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.circle_support_service import CircleSupportService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class CircleSupportController:
    """Circle Support controller for managing support networks"""

    def __init__(self):
        self.service = CircleSupportService()

    @jwt_required()
    @handle_exceptions
    def invite_member(self):
        """Invite a member to support circle"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'email' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'email is required'
            }), 400
        
        if 'relationship' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'relationship is required'
            }), 400
        
        result = self.service.invite_member(
            user_id=user_id,
            member_email=data['email'],
            relationship=data['relationship'],
            nickname=data.get('nickname')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result.get('message', 'Invitation sent'),
                'data': result.get('circle')
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @handle_exceptions
    def accept_invitation(self):
        """Accept a circle invitation"""
        data = request.get_json()
        
        if 'token' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'token is required'
            }), 400
        
        # Get member from token (in real implementation, extract from JWT or token)
        # For now, assume user is authenticated
        from flask_jwt_extended import get_jwt_identity
        member_id = get_jwt_identity()
        
        if not member_id:
            return jsonify({
                'success': False,
                'error': ErrorCodes.UNAUTHORIZED,
                'message': 'Authentication required'
            }), 401
        
        result = self.service.accept_invitation(member_id, data['token'])
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'data': result.get('circle')
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def remove_member(self, member_id):
        """Remove a member from circle"""
        user_id = get_jwt_identity()
        
        result = self.service.remove_member(user_id, member_id)
        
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
    def get_circle(self):
        """Get user's support circle"""
        user_id = get_jwt_identity()
        
        result = self.service.get_circle(user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': {
                    'my_circle': result['my_circle'],
                    'member_of': result['member_of']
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
    def update_permissions(self, member_id):
        """Update member permissions"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Permissions data is required'
            }), 400
        
        result = self.service.update_permissions(user_id, member_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'data': result['circle']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_circle_activity(self):
        """Get recent activity from circle members"""
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 20, type=int)
        
        result = self.service.get_circle_activity(user_id, limit)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['activity']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400