"""
Report routes
"""
from flask import Blueprint
from app.controllers.report_controller import ReportController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('reports', __name__)
controller = ReportController()

@bp.route('/', methods=['POST'])
@AuthMiddleware.jwt_required
def generate_report():
    """Generate a report"""
    return controller.generate_report()

@bp.route('/', methods=['GET'])
@AuthMiddleware.jwt_required
def get_reports():
    """Get list of generated reports"""
    return controller.get_reports()

@bp.route('/<int:report_id>/download', methods=['GET'])
@AuthMiddleware.jwt_required
def download_report(report_id):
    """Download a generated report"""
    return controller.download_report(report_id)