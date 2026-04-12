"""
Report Controller - Report generation and management
"""
from flask import request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from datetime import datetime
import io

from app.services.reporting_service import ReportingService
from app.utils.decorators import handle_exceptions, admin_required
from app.constants.error_codes import ErrorCodes

class ReportController:
    """Report controller for generating reports"""

    def __init__(self):
        self.service = ReportingService()

    @jwt_required()
    @admin_required
    @handle_exceptions
    def generate_report(self):
        """Generate a report"""
        data = request.get_json()
        
        if 'report_type' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'report_type is required'
            }), 400
        
        report_type = data['report_type']
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        format = data.get('format', 'json')
        
        # Parse dates
        if start_date:
            try:
                start_date = datetime.fromisoformat(start_date)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.INVALID_DATE,
                    'message': 'Invalid start_date format'
                }), 400
        else:
            start_date = datetime.utcnow().replace(day=1)  # First of month
        
        if end_date:
            try:
                end_date = datetime.fromisoformat(end_date)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.INVALID_DATE,
                    'message': 'Invalid end_date format'
                }), 400
        else:
            end_date = datetime.utcnow()
        
        # Generate report based on type
        if report_type == 'donation':
            report_data = self.service.generate_donation_report(start_date, end_date)
        elif report_type == 'crisis':
            report_data = self.service.generate_crisis_report(start_date, end_date)
        elif report_type == 'user_activity':
            report_data = self.service.generate_user_activity_report(start_date, end_date)
        elif report_type == 'system_health':
            report_data = self.service.generate_system_health_report()
        else:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_FIELD,
                'message': f'Invalid report_type: {report_type}'
            }), 400
        
        # Save and return
        user_id = get_jwt_identity()
        result = self.service.save_report(user_id, report_type, report_data, format)
        
        if result['success']:
            if format == 'csv':
                return send_file(
                    io.BytesIO(result['file']),
                    mimetype='text/csv',
                    as_attachment=True,
                    download_name=result['report']['file_name']
                )
            else:
                return jsonify({
                    'success': True,
                    'data': report_data,
                    'report': result['report']
                }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @admin_required
    @handle_exceptions
    def get_reports(self):
        """Get list of generated reports"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        report_type = request.args.get('type')
        
        from app.models.report import Report
        query = Report.query
        
        if report_type:
            query = query.filter_by(report_type=report_type)
        
        paginated = query.order_by(Report.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [r.to_dict() for r in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def download_report(self, report_id):
        """Download a generated report"""
        user_id = get_jwt_identity()
        
        from app.models.report import Report
        report = Report.query.get(report_id)
        
        if not report:
            return jsonify({
                'success': False,
                'error': ErrorCodes.NOT_FOUND,
                'message': 'Report not found'
            }), 404
        
        # In production, you'd retrieve the file from storage
        # For now, return a placeholder
        return jsonify({
            'success': True,
            'data': {
                'report': report.to_dict(),
                'download_url': f"/api/v1/reports/{report_id}/download"
            }
        }), 200