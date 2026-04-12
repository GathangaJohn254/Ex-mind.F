"""
Notification routes
"""
from flask import Blueprint
from app.controllers.notification_controller import NotificationController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('notifications', __name__)
controller = NotificationController()

@bp.route('/', methods=['GET'])
@AuthMiddleware.jwt_required
def get_notifications():
    """Get user's notifications"""
    return controller.get_notifications()

@bp.route('/read', methods=['POST'])
@AuthMiddleware.jwt_required
def mark_read():
    """Mark notifications as read"""
    return controller.mark_read()

@bp.route('/read-all', methods=['POST'])
@AuthMiddleware.jwt_required
def mark_all_read():
    """Mark all notifications as read"""
    return controller.mark_all_read()

@bp.route('/unread-count', methods=['GET'])
@AuthMiddleware.jwt_required
def get_unread_count():
    """Get unread notifications count"""
    return controller.get_unread_count()

@bp.route('/<int:notification_id>', methods=['DELETE'])
@AuthMiddleware.jwt_required
def delete_notification(notification_id):
    """Delete a notification"""
    return controller.delete_notification(notification_id)

@bp.route('/preferences', methods=['GET'])
@AuthMiddleware.jwt_required
def get_preferences():
    """Get notification preferences"""
    return controller.get_preferences()

@bp.route('/preferences', methods=['PUT'])
@AuthMiddleware.jwt_required
def update_preferences():
    """Update notification preferences"""
    return controller.update_preferences()