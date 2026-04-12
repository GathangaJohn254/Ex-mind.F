"""
Authentication routes
"""
from flask import Blueprint, request, jsonify
from app.controllers.auth_controller import AuthController

bp = Blueprint('auth', __name__)
controller = AuthController()

@bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    return controller.register()

@bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    return controller.login()

@bp.route('/refresh', methods=['POST'])
def refresh():
    """Refresh access token"""
    return controller.refresh_token()

@bp.route('/logout', methods=['POST'])
def logout():
    """Logout user"""
    return controller.logout()

@bp.route('/verify-email/<token>', methods=['GET'])
def verify_email(token):
    """Verify user email"""
    return controller.verify_email(token)

@bp.route('/resend-verification', methods=['POST'])
def resend_verification():
    """Resend verification email"""
    return controller.resend_verification()

@bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Request password reset"""
    return controller.forgot_password()

@bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password with token"""
    return controller.reset_password()

@bp.route('/change-password', methods=['POST'])
def change_password():
    """Change password (authenticated)"""
    return controller.change_password()

@bp.route('/me', methods=['GET'])
def get_current_user():
    """Get current authenticated user"""
    return controller.get_current_user()