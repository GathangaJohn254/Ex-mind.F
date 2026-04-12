"""
Volunteer management routes
"""
from flask import Blueprint
from app.controllers.volunteer_controller import VolunteerController
from app.middleware.auth_middleware import AuthMiddleware, permission_required

bp = Blueprint('volunteer', __name__)
controller = VolunteerController()

@bp.route('/dashboard', methods=['GET'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def get_dashboard():
    """Get volunteer dashboard data"""
    return controller.get_dashboard()

@bp.route('/profile', methods=['GET'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def get_profile():
    """Get volunteer profile"""
    return controller.get_profile()

@bp.route('/profile', methods=['PUT'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def update_profile():
    """Update volunteer profile"""
    return controller.update_profile()

@bp.route('/availability', methods=['GET'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def get_availability():
    """Get volunteer availability"""
    return controller.get_availability()

@bp.route('/availability', methods=['PUT'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def update_availability():
    """Update volunteer availability"""
    return controller.update_availability()

@bp.route('/sessions', methods=['GET'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def get_sessions():
    """Get volunteer's sessions"""
    return controller.get_sessions()

@bp.route('/sessions/<int:session_id>', methods=['GET'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def get_session(session_id):
    """Get specific session details"""
    return controller.get_session(session_id)

@bp.route('/sessions/<int:session_id>/notes', methods=['POST'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:add_notes')
def add_session_notes(session_id):
    """Add notes to session"""
    return controller.add_session_notes(session_id)

@bp.route('/sessions/<int:session_id>/complete', methods=['POST'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def complete_session(session_id):
    """Mark session as completed"""
    return controller.complete_session(session_id)

@bp.route('/status', methods=['POST'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def update_status():
    """Update online/offline status"""
    return controller.update_status()

@bp.route('/stats', methods=['GET'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:access')
def get_stats():
    """Get volunteer statistics"""
    return controller.get_stats()