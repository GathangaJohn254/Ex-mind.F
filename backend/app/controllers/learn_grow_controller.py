"""
Learn & Grow Controller - Educational resources
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.learning_service import LearningService
from app.utils.decorators import handle_exceptions
from app.constants.error_codes import ErrorCodes

class LearnGrowController:
    """Learn & Grow controller for educational resources"""

    def __init__(self):
        self.service = LearningService()

    @handle_exceptions
    def get_resources(self):
        """Get learning resources with filters"""
        category = request.args.get('category')
        content_type = request.args.get('content_type')
        difficulty = request.args.get('difficulty')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = self.service.get_resources(category, content_type, difficulty, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_resource(self, resource_id):
        """Get specific resource"""
        user_id = get_jwt_identity()
        
        result = self.service.get_resource(resource_id, user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': {
                    'resource': result['resource'],
                    'progress': result.get('progress')
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @handle_exceptions
    def track_progress(self, resource_id):
        """Track user's progress on a resource"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'progress_percent' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'progress_percent is required'
            }), 400
        
        result = self.service.track_progress(
            user_id=user_id,
            resource_id=resource_id,
            progress_percent=data['progress_percent'],
            position=data.get('position'),
            time_spent=data.get('time_spent')
        )
        
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def mark_completed(self, resource_id):
        """Mark resource as completed"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        result = self.service.mark_completed(
            user_id=user_id,
            resource_id=resource_id,
            rating=data.get('rating'),
            feedback=data.get('feedback')
        )
        
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_user_progress(self):
        """Get user's learning progress"""
        user_id = get_jwt_identity()
        
        result = self.service.get_user_progress(user_id)
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_recommendations(self):
        """Get personalized resource recommendations"""
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 5, type=int)
        
        result = self.service.get_recommendations(user_id, limit)
        return jsonify(result), 200

    @handle_exceptions
    def search_resources(self):
        """Search learning resources"""
        query = request.args.get('q')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        if not query:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Search query is required'
            }), 400
        
        result = self.service.search_resources(query, page, per_page)
        return jsonify(result), 200