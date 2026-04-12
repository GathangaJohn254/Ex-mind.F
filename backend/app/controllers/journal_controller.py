"""
Journal Controller - Journal entry management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.journal_service import JournalService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class JournalController:
    """Journal controller for managing journal entries"""

    def __init__(self):
        self.service = JournalService()

    @jwt_required()
    @handle_exceptions
    def create_entry(self):
        """Create a journal entry"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'content' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'content is required'
            }), 400
        
        result = self.service.create_entry(user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Journal entry created',
                'data': result['entry']
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_entries(self):
        """Get user's journal entries"""
        user_id = get_jwt_identity()
        entry_type = request.args.get('type')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = self.service.get_entries(user_id, entry_type, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_entry(self, entry_id):
        """Get specific journal entry"""
        user_id = get_jwt_identity()
        
        result = self.service.get_entry(entry_id, user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['entry']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @handle_exceptions
    def update_entry(self, entry_id):
        """Update journal entry"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.update_entry(entry_id, user_id, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Journal entry updated',
                'data': result['entry']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def delete_entry(self, entry_id):
        """Delete journal entry"""
        user_id = get_jwt_identity()
        
        result = self.service.delete_entry(entry_id, user_id)
        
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
    def share_entry(self, entry_id):
        """Share journal entry with circle members"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'share_with' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'share_with is required'
            }), 400
        
        result = self.service.share_entry(entry_id, user_id, data['share_with'])
        
        return jsonify(result), 200