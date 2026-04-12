"""
Circle Support routes
"""
from flask import Blueprint
from app.controllers.circle_support_controller import CircleSupportController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('circle', __name__)
controller = CircleSupportController()

@bp.route('/invite', methods=['POST'])
@AuthMiddleware.jwt_required
def invite_member():
    """Invite a member to support circle"""
    return controller.invite_member()

@bp.route('/accept', methods=['POST'])
def accept_invitation():
    """Accept a circle invitation"""
    return controller.accept_invitation()

@bp.route('/members/<int:member_id>', methods=['DELETE'])
@AuthMiddleware.jwt_required
def remove_member(member_id):
    """Remove a member from circle"""
    return controller.remove_member(member_id)

@bp.route('/', methods=['GET'])
@AuthMiddleware.jwt_required
def get_circle():
    """Get user's support circle"""
    return controller.get_circle()

@bp.route('/members/<int:member_id>/permissions', methods=['PUT'])
@AuthMiddleware.jwt_required
def update_permissions(member_id):
    """Update member permissions"""
    return controller.update_permissions(member_id)

@bp.route('/activity', methods=['GET'])
@AuthMiddleware.jwt_required
def get_circle_activity():
    """Get recent activity from circle members"""
    return controller.get_circle_activity()