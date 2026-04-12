"""
Mood routes
"""
from flask import Blueprint
from app.controllers.mood_controller import MoodController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('mood', __name__)
controller = MoodController()

@bp.route('/', methods=['POST'])
@AuthMiddleware.jwt_required
def create_mood():
    """Create a mood entry"""
    return controller.create_mood()

@bp.route('/<int:mood_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def get_mood(mood_id):
    """Get specific mood entry"""
    return controller.get_mood(mood_id)

@bp.route('/<int:mood_id>', methods=['PUT'])
@AuthMiddleware.jwt_required
def update_mood(mood_id):
    """Update mood entry"""
    return controller.update_mood(mood_id)

@bp.route('/<int:mood_id>', methods=['DELETE'])
@AuthMiddleware.jwt_required
def delete_mood(mood_id):
    """Delete mood entry"""
    return controller.delete_mood(mood_id)

@bp.route('/history', methods=['GET'])
@AuthMiddleware.jwt_required
def get_mood_history():
    """Get mood history"""
    return controller.get_mood_history()

@bp.route('/trends', methods=['GET'])
@AuthMiddleware.jwt_required
def get_mood_trends():
    """Get mood trend analysis"""
    return controller.get_mood_trends()