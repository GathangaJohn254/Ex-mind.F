"""
Daily Check-in routes
"""
from flask import Blueprint
from app.controllers.daily_checkin_controller import DailyCheckinController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('daily_checkin', __name__)
controller = DailyCheckinController()

@bp.route('/', methods=['POST'])
@AuthMiddleware.jwt_required
def create_checkin():
    """Create or update daily check-in"""
    return controller.create_checkin()

@bp.route('/', methods=['GET'])
@AuthMiddleware.jwt_required
def get_checkin():
    """Get check-in for today or specific date"""
    return controller.get_checkin()

@bp.route('/history', methods=['GET'])
@AuthMiddleware.jwt_required
def get_checkin_history():
    """Get check-in history"""
    return controller.get_checkin_history()

@bp.route('/weekly-summary', methods=['GET'])
@AuthMiddleware.jwt_required
def get_weekly_summary():
    """Get weekly check-in summary"""
    return controller.get_weekly_summary()

@bp.route('/reminder', methods=['POST'])
@AuthMiddleware.jwt_required
def send_reminder():
    """Send daily check-in reminder"""
    return controller.send_reminder()