"""
Crisis management routes
"""
from flask import Blueprint
from app.controllers.crisis_controller import CrisisController
from app.middleware.auth_middleware import AuthMiddleware, permission_required

bp = Blueprint('crisis', __name__)
controller = CrisisController()

@bp.route('/detect', methods=['POST'])
@AuthMiddleware.jwt_required
def detect_crisis():
    """Detect crisis from conversation"""
    return controller.detect_crisis()

@bp.route('/alerts', methods=['GET'])
@AuthMiddleware.jwt_required
def get_alerts():
    """Get crisis alerts for user"""
    return controller.get_alerts()

@bp.route('/alerts/<int:alert_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def get_alert(alert_id):
    """Get specific crisis alert"""
    return controller.get_alert(alert_id)

@bp.route('/alerts/<int:alert_id>/escalate', methods=['POST'])
@AuthMiddleware.jwt_required
def escalate_alert(alert_id):
    """Escalate crisis alert to volunteer"""
    return controller.escalate_alert(alert_id)

@bp.route('/alerts/<int:alert_id>/resolve', methods=['POST'])
@AuthMiddleware.jwt_required
def resolve_alert(alert_id):
    """Mark crisis alert as resolved"""
    return controller.resolve_alert(alert_id)

@bp.route('/alerts/<int:alert_id>/followup', methods=['POST'])
@AuthMiddleware.jwt_required
def add_followup(alert_id):
    """Add follow-up note to crisis alert"""
    return controller.add_followup(alert_id)

@bp.route('/volunteer/alerts', methods=['GET'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:view_alerts')
def get_volunteer_alerts():
    """Get alerts assigned to volunteer"""
    return controller.get_volunteer_alerts()

@bp.route('/volunteer/alerts/<int:alert_id>/accept', methods=['POST'])
@AuthMiddleware.jwt_required
@permission_required('volunteer:handle_crisis')
def accept_alert(alert_id):
    """Accept a crisis alert assignment"""
    return controller.accept_alert(alert_id)

@bp.route('/safety-plan', methods=['GET'])
@AuthMiddleware.jwt_required
def get_safety_plan():
    """Get user's safety plan"""
    return controller.get_safety_plan()

@bp.route('/safety-plan', methods=['POST'])
@AuthMiddleware.jwt_required
def create_safety_plan():
    """Create or update safety plan"""
    return controller.create_safety_plan()

@bp.route('/emergency-contacts', methods=['GET'])
@AuthMiddleware.jwt_required
def get_emergency_contacts():
    """Get emergency contacts"""
    return controller.get_emergency_contacts()

@bp.route('/emergency-contacts', methods=['POST'])
@AuthMiddleware.jwt_required
def add_emergency_contact():
    """Add emergency contact"""
    return controller.add_emergency_contact()