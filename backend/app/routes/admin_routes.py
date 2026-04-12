"""
Admin routes - Administrative endpoints
"""
from flask import Blueprint
from app.controllers.admin_controller import AdminController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('admin', __name__)
controller = AdminController()

@bp.route('/dashboard/stats', methods=['GET'])
@AuthMiddleware.jwt_required
def get_dashboard_stats():
    """Get dashboard statistics"""
    return controller.get_dashboard_stats()

@bp.route('/activity', methods=['GET'])
@AuthMiddleware.jwt_required
def get_recent_activity():
    """Get recent activity logs"""
    return controller.get_recent_activity()

@bp.route('/analytics/users', methods=['GET'])
@AuthMiddleware.jwt_required
def get_user_analytics():
    """Get user analytics"""
    return controller.get_user_analytics()

@bp.route('/analytics/donations', methods=['GET'])
@AuthMiddleware.jwt_required
def get_donation_analytics():
    """Get donation analytics"""
    return controller.get_donation_analytics()

@bp.route('/analytics/crisis', methods=['GET'])
@AuthMiddleware.jwt_required
def get_crisis_analytics():
    """Get crisis analytics"""
    return controller.get_crisis_analytics()

@bp.route('/health', methods=['GET'])
@AuthMiddleware.jwt_required
def get_system_health():
    """Get system health status"""
    return controller.get_system_health()

@bp.route('/users', methods=['GET'])
@AuthMiddleware.jwt_required
def get_all_users():
    """Get all users"""
    return controller.get_all_users()

@bp.route('/users/search', methods=['GET'])
@AuthMiddleware.jwt_required
def search_users():
    """Search users"""
    return controller.search_users()

@bp.route('/users/<int:user_id>/manage', methods=['POST'])
@AuthMiddleware.jwt_required
def manage_user(user_id):
    """Manage user (ban, activate, etc.)"""
    return controller.manage_user(user_id)

@bp.route('/export', methods=['GET'])
@AuthMiddleware.jwt_required
def export_data():
    """Export system data"""
    return controller.export_data()