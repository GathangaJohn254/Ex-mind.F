"""
Admin Controller - Administrative operations
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.admin_service import AdminService
from app.utils.decorators import handle_exceptions, admin_required
from app.utils.validators import validate_date_range
from app.constants.error_codes import ErrorCodes

class AdminController:
    """Admin controller for administrative operations"""

    def __init__(self):
        self.service = AdminService()

    @jwt_required()
    @admin_required
    @handle_exceptions
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        stats = self.service.get_dashboard_stats()
        return jsonify({
            'success': True,
            'data': stats
        }), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def get_recent_activity(self):
        """Get recent activity logs"""
        limit = request.args.get('limit', 50, type=int)
        activity = self.service.get_recent_activity(limit)
        return jsonify({
            'success': True,
            'data': activity
        }), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def get_user_analytics(self):
        """Get user analytics"""
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date and end_date:
            is_valid, msg = validate_date_range(start_date, end_date)
            if not is_valid:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.INVALID_DATE,
                    'message': msg
                }), 400
        
        analytics = self.service.get_user_analytics(start_date, end_date)
        return jsonify({
            'success': True,
            'data': analytics
        }), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def get_donation_analytics(self):
        """Get donation analytics"""
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        analytics = self.service.get_donation_analytics(start_date, end_date)
        return jsonify({
            'success': True,
            'data': analytics
        }), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def get_crisis_analytics(self):
        """Get crisis analytics"""
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        analytics = self.service.get_crisis_analytics(start_date, end_date)
        return jsonify({
            'success': True,
            'data': analytics
        }), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def get_system_health(self):
        """Get system health status"""
        health = self.service.get_system_health()
        return jsonify({
            'success': True,
            'data': health
        }), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def manage_user(self, user_id):
        """Manage user (ban, activate, make admin, etc.)"""
        data = request.get_json()
        action = data.get('action')
        
        if not action:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Action is required'
            }), 400
        
        result = self.service.manage_user(user_id, action, data)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'user': result.get('user')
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
    def get_all_users(self):
        """Get all users"""
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        role = request.args.get('role')
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        
        result = self.service.get_all_users(page, per_page, role, active_only)
        return jsonify(result), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def search_users(self):
        """Search users"""
        query = request.args.get('q')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        if not query:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Search query is required'
            }), 400
        
        from app.services.user_service import UserService
        user_service = UserService()
        result = user_service.search_users(query, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @admin_required
    @handle_exceptions
    def export_data(self):
        """Export system data"""
        export_type = request.args.get('type', 'all')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        format = request.args.get('format', 'json')
        
        result = self.service.export_system_data(export_type, start_date, end_date)
        
        if format == 'csv':
            import csv
            import io
            
            output = io.StringIO()
            if export_type == 'users' or export_type == 'all':
                users = result['data'].get('users', [])
                if users:
                    writer = csv.DictWriter(output, fieldnames=users[0].keys())
                    writer.writeheader()
                    writer.writerows(users)
            
            return jsonify({
                'success': True,
                'data': output.getvalue(),
                'format': 'csv'
            }), 200
        else:
            return jsonify(result), 200