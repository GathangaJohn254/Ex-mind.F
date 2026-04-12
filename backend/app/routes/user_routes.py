"""
User routes
"""
from flask import Blueprint
from app.controllers.user_controller import UserController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('users', __name__)
controller = UserController()

@bp.route('/profile', methods=['GET'])
@AuthMiddleware.jwt_required
def get_profile():
    """Get user profile"""
    return controller.get_profile()

@bp.route('/profile', methods=['PUT'])
@AuthMiddleware.jwt_required
def update_profile():
    """Update user profile"""
    return controller.update_profile()

@bp.route('/change-email', methods=['POST'])
@AuthMiddleware.jwt_required
def change_email():
    """Change user email"""
    return controller.change_email()

@bp.route('/change-phone', methods=['POST'])
@AuthMiddleware.jwt_required
def change_phone():
    """Change user phone number"""
    return controller.change_phone()

@bp.route('/stats', methods=['GET'])
@AuthMiddleware.jwt_required
def get_stats():
    """Get user statistics"""
    return controller.get_stats()

@bp.route('/delete-account', methods=['POST'])
@AuthMiddleware.jwt_required
def delete_account():
    """Delete user account"""
    return controller.delete_account()