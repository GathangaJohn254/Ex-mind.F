"""
Audit Service - Activity logging and tracking
"""
from datetime import datetime, timedelta
from flask import request
from sqlalchemy import func, desc

from app.extensions import db
from app.models.audit_log import AuditLog
from app.models.user import User
from app.utils.logger import get_logger

logger = get_logger(__name__)

class AuditService:
    """Service for audit logging and tracking"""

    def log_action(self, user_id: int, action: str, resource_type: str = None,
                   resource_id: str = None, resource_name: str = None,
                   old_values: dict = None, new_values: dict = None,
                   status: str = 'success', error_message: str = None) -> None:
        """Log user action"""
        try:
            # Get IP from request context if available
            ip_address = None
            user_agent = None
            method = None
            endpoint = None

            try:
                if request:
                    ip_address = request.remote_addr
                    user_agent = request.headers.get('User-Agent')
                    method = request.method
                    endpoint = request.endpoint
            except RuntimeError:
                # Outside request context
                pass

            audit = AuditLog(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                resource_name=resource_name,
                ip_address=ip_address,
                user_agent=user_agent,
                method=method,
                endpoint=endpoint,
                old_values=old_values,
                new_values=new_values,
                status=status,
                error_message=error_message
            )

            db.session.add(audit)
            db.session.commit()

        except Exception as e:
            logger.error(f"Failed to log audit: {str(e)}")

    def get_user_audit_logs(self, user_id: int, page: int = 1,
                            per_page: int = 50, action: str = None) -> dict:
        """Get audit logs for a specific user"""
        query = AuditLog.query.filter_by(user_id=user_id)

        if action:
            query = query.filter_by(action=action)

        paginated = query.order_by(desc(AuditLog.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'logs': [log.to_dict() for log in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_action_logs(self, action: str, start_date: str = None,
                        end_date: str = None, page: int = 1, per_page: int = 50) -> dict:
        """Get logs by action type"""
        query = AuditLog.query.filter_by(action=action)

        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        if end_date:
            query = query.filter(AuditLog.created_at <= end_date)

        paginated = query.order_by(desc(AuditLog.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'logs': [log.to_dict() for log in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_activity_summary(self, days: int = 7) -> dict:
        """Get summary of activity over period"""
        start_date = datetime.utcnow() - timedelta(days=days)

        # Count by action
        action_counts = db.session.query(
            AuditLog.action,
            func.count(AuditLog.log_id).label('count')
        ).filter(
            AuditLog.created_at >= start_date
        ).group_by(AuditLog.action).all()

        # Count by status
        status_counts = db.session.query(
            AuditLog.status,
            func.count(AuditLog.log_id).label('count')
        ).filter(
            AuditLog.created_at >= start_date
        ).group_by(AuditLog.status).all()

        # Daily activity
        daily_activity = db.session.query(
            func.date(AuditLog.created_at).label('date'),
            func.count(AuditLog.log_id).label('count')
        ).filter(
            AuditLog.created_at >= start_date
        ).group_by(func.date(AuditLog.created_at)).order_by('date').all()

        return {
            'period_days': days,
            'total_actions': sum(a.count for a in action_counts),
            'action_breakdown': [
                {'action': a.action, 'count': a.count}
                for a in action_counts
            ],
            'status_breakdown': [
                {'status': s.status, 'count': s.count}
                for s in status_counts
            ],
            'daily_activity': [
                {'date': str(d.date), 'count': d.count}
                for d in daily_activity
            ]
        }

    def search_logs(self, query: str, page: int = 1, per_page: int = 50) -> dict:
        """Search audit logs"""
        search = f"%{query}%"

        logs = AuditLog.query.filter(
            db.or_(
                AuditLog.action.like(search),
                AuditLog.resource_type.like(search),
                AuditLog.resource_name.like(search),
                AuditLog.error_message.like(search)
            )
        ).order_by(desc(AuditLog.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'logs': [log.to_dict() for log in logs.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': logs.total,
                'pages': logs.pages
            }
        }

    def export_audit_logs(self, start_date: str = None, end_date: str = None) -> list:
        """Export audit logs for reporting"""
        query = AuditLog.query

        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        if end_date:
            query = query.filter(AuditLog.created_at <= end_date)

        logs = query.order_by(desc(AuditLog.created_at)).all()

        return [log.to_dict() for log in logs]