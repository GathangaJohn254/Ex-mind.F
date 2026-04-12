"""
Learn & Grow routes
"""
from flask import Blueprint
from app.controllers.learn_grow_controller import LearnGrowController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('learn_grow', __name__)
controller = LearnGrowController()

@bp.route('/resources', methods=['GET'])
def get_resources():
    """Get learning resources"""
    return controller.get_resources()

@bp.route('/resources/<int:resource_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def get_resource(resource_id):
    """Get specific resource"""
    return controller.get_resource(resource_id)

@bp.route('/resources/<int:resource_id>/progress', methods=['POST'])
@AuthMiddleware.jwt_required
def track_progress(resource_id):
    """Track progress on a resource"""
    return controller.track_progress(resource_id)

@bp.route('/resources/<int:resource_id>/complete', methods=['POST'])
@AuthMiddleware.jwt_required
def mark_completed(resource_id):
    """Mark resource as completed"""
    return controller.mark_completed(resource_id)

@bp.route('/progress', methods=['GET'])
@AuthMiddleware.jwt_required
def get_user_progress():
    """Get user's learning progress"""
    return controller.get_user_progress()

@bp.route('/recommendations', methods=['GET'])
@AuthMiddleware.jwt_required
def get_recommendations():
    """Get personalized recommendations"""
    return controller.get_recommendations()

@bp.route('/search', methods=['GET'])
def search_resources():
    """Search learning resources"""
    return controller.search_resources()