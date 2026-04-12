"""
Preference routes
"""
from flask import Blueprint
from app.controllers.preference_controller import PreferenceController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('preferences', __name__)
controller = PreferenceController()

@bp.route('/', methods=['GET'])
@AuthMiddleware.jwt_required
def get_preferences():
    """Get user preferences"""
    return controller.get_preferences()

@bp.route('/', methods=['PUT'])
@AuthMiddleware.jwt_required
def update_preferences():
    """Update user preferences"""
    return controller.update_preferences()

@bp.route('/reset', methods=['POST'])
@AuthMiddleware.jwt_required
def reset_preferences():
    """Reset preferences to defaults"""
    return controller.reset_preferences()