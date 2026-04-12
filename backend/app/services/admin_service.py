"""
Admin Service - Administrative operations
"""
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from flask import current_app

from app.extensions import db
from app.models.user import User
from app.models.volunteer import Volunteer
from app.models.donation import Donation
from app.models.crisis_alert import CrisisAlert
from app.models.booking import Booking
from app.models.audit_log import AuditLog
from app.utils.logger import get_logger
from app.constants.payment_status import PaymentStatus
from app.constants.booking_status import BookingStatus

logger = get_logger(__name__)

class AdminService:
    """Service for administrative operations"""

    def get_dashboard_stats(self) -> dict:
        """Get dashboard statistics for admin"""
        now = datetime.utcnow()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = now - timedelta(days=7)

        # User stats
        total_users = User.query.filter_by(is_active=True, is_admin=False, is_volunteer=False).count()
        total_volunteers = User.query.filter_by(is_volunteer=True, is_active=True).count()
        new_users_today = User.query.filter(User.created_at >= today_start).count()
        new_users_week = User.query.filter(User.created_at >= week_ago).count()

        # Donation stats
        total_donations = db.session.query(func.sum(Donation.amount)).filter(
            Donation.payment_status == PaymentStatus.COMPLETED
        ).scalar() or 0
        donation_count = Donation.query.filter_by(payment_status=PaymentStatus.COMPLETED).count()
        donations_this_month = Donation.query.filter(
            Donation.completed_at >= (now - timedelta(days=30)),
            Donation.payment_status == PaymentStatus.COMPLETED
        ).count()

        # Crisis stats
        crisis_today = CrisisAlert.query.filter(
            CrisisAlert.detected_at >= today_start
        ).count()
        crisis_escalated = CrisisAlert.query.filter_by(escalated=True).count()
        crisis_resolved = CrisisAlert.query.filter_by(resolved=True).count()

        # Booking stats
        bookings_today = Booking.query.filter(
            Booking.scheduled_start >= today_start,
            Booking.status == BookingStatus.CONFIRMED
        ).count()
        completed_sessions = Booking.query.filter_by(status=BookingStatus.COMPLETED).count()
        cancelled_sessions = Booking.query.filter_by(status=BookingStatus.CANCELLED).count()

        return {
            'users': {
                'total': total_users,
                'total_volunteers': total_volunteers,
                'new_today': new_users_today,
                'new_week': new_users_week
            },
            'donations': {
                'total_amount': float(total_donations),
                'count': donation_count,
                'this_month': donations_this_month
            },
            'crisis': {
                'today': crisis_today,
                'escalated': crisis_escalated,
                'resolved': crisis_resolved
            },
            'bookings': {
                'today': bookings_today,
                'completed': completed_sessions,
                'cancelled': cancelled_sessions
            }
        }

    def get_recent_activity(self, limit: int = 50) -> dict:
        """Get recent activity logs"""
        logs = AuditLog.query.order_by(desc(AuditLog.created_at)).limit(limit).all()

        return {
            'logs': [log.to_dict() for log in logs]
        }

    def get_user_analytics(self, start_date: str = None, end_date: str = None) -> dict:
        """Get user analytics"""
        query = User.query.filter_by(is_active=True)

        if start_date:
            query = query.filter(User.created_at >= start_date)
        if end_date:
            query = query.filter(User.created_at <= end_date)

        # Daily signups
        daily_signups = db.session.query(
            func.date(User.created_at).label('date'),
            func.count(User.user_id).label('count')
        ).group_by(func.date(User.created_at)).order_by(desc('date')).limit(30).all()

        # User retention (users who logged in within last 30 days)
        month_ago = datetime.utcnow() - timedelta(days=30)
        active_users = User.query.filter(User.last_login >= month_ago).count()
        total_users = User.query.filter_by(is_active=True).count()
        retention_rate = (active_users / total_users * 100) if total_users > 0 else 0

        return {
            'total_users': total_users,
            'active_users': active_users,
            'retention_rate': round(retention_rate, 2),
            'daily_signups': [
                {'date': str(d.date), 'count': d.count}
                for d in daily_signups
            ]
        }

    def get_donation_analytics(self, start_date: str = None, end_date: str = None) -> dict:
        """Get donation analytics"""
        query = Donation.query.filter_by(payment_status=PaymentStatus.COMPLETED)

        if start_date:
            query = query.filter(Donation.completed_at >= start_date)
        if end_date:
            query = query.filter(Donation.completed_at <= end_date)

        # Daily donations
        daily = db.session.query(
            func.date(Donation.completed_at).label('date'),
            func.count(Donation.donation_id).label('count'),
            func.sum(Donation.amount).label('amount')
        ).filter(
            Donation.payment_status == PaymentStatus.COMPLETED
        ).group_by(func.date(Donation.completed_at)).order_by(desc('date')).limit(30).all()

        # Donation by purpose
        by_purpose = db.session.query(
            Donation.purpose,
            func.count(Donation.donation_id).label('count'),
            func.sum(Donation.amount).label('amount')
        ).filter(
            Donation.payment_status == PaymentStatus.COMPLETED
        ).group_by(Donation.purpose).all()

        # Donation by type
        by_type = db.session.query(
            Donation.donation_type,
            func.count(Donation.donation_id).label('count'),
            func.sum(Donation.amount).label('amount')
        ).filter(
            Donation.payment_status == PaymentStatus.COMPLETED
        ).group_by(Donation.donation_type).all()

        return {
            'daily': [
                {'date': str(d.date), 'count': d.count, 'amount': float(d.amount)}
                for d in daily
            ],
            'by_purpose': [
                {'purpose': p.purpose, 'count': p.count, 'amount': float(p.amount)}
                for p in by_purpose
            ],
            'by_type': [
                {'type': t.donation_type, 'count': t.count, 'amount': float(t.amount)}
                for t in by_type
            ]
        }

    def get_crisis_analytics(self, start_date: str = None, end_date: str = None) -> dict:
        """Get crisis analytics"""
        query = CrisisAlert.query

        if start_date:
            query = query.filter(CrisisAlert.detected_at >= start_date)
        if end_date:
            query = query.filter(CrisisAlert.detected_at <= end_date)

        # By risk level
        by_risk = query.with_entities(
            CrisisAlert.risk_level,
            func.count(CrisisAlert.alert_id).label('count')
        ).group_by(CrisisAlert.risk_level).all()

        # Resolution rate
        resolved = query.filter_by(resolved=True).count()
        total = query.count()
        resolution_rate = (resolved / total * 100) if total > 0 else 0

        # Average response time
        response_times = db.session.query(
            CrisisAlert.volunteer_response_time
        ).filter(
            CrisisAlert.volunteer_response_time.isnot(None)
        ).all()
        avg_response_time = sum(t[0] for t in response_times) / len(response_times) if response_times else 0

        return {
            'by_risk_level': [
                {'level': r.risk_level, 'count': r.count}
                for r in by_risk
            ],
            'total_crises': total,
            'resolved': resolved,
            'resolution_rate': round(resolution_rate, 2),
            'avg_response_time_seconds': round(avg_response_time, 2)
        }

    def get_system_health(self) -> dict:
        """Get system health status"""
        from app.extensions import db
        import redis

        # Database health
        db_health = True
        try:
            db.session.execute('SELECT 1')
        except Exception:
            db_health = False

        # Redis health
        redis_health = True
        try:
            r = redis.from_url(current_app.config['REDIS_URL'])
            r.ping()
        except Exception:
            redis_health = False

        # Queue health (Celery)
        from app.tasks.celery_app import celery
        queue_health = celery.control.ping(timeout=1) is not None

        return {
            'status': 'healthy' if all([db_health, redis_health, queue_health]) else 'degraded',
            'database': 'up' if db_health else 'down',
            'redis': 'up' if redis_health else 'down',
            'celery': 'up' if queue_health else 'down',
            'timestamp': datetime.utcnow().isoformat()
        }

    def manage_user(self, user_id: int, action: str, data: dict = None) -> dict:
        """Manage user (ban, activate, delete)"""
        user = User.query.get(user_id)

        if not user:
            return {'success': False, 'error': 'USER_NOT_FOUND', 'message': 'User not found'}

        if action == 'ban':
            user.is_banned = True
            user.is_active = False
            message = 'User banned'
        elif action == 'unban':
            user.is_banned = False
            user.is_active = True
            message = 'User unbanned'
        elif action == 'activate':
            user.is_active = True
            message = 'User activated'
        elif action == 'deactivate':
            user.is_active = False
            message = 'User deactivated'
        elif action == 'make_admin':
            user.is_admin = True
            message = 'User promoted to admin'
        elif action == 'remove_admin':
            user.is_admin = False
            message = 'Admin privileges removed'
        elif action == 'make_volunteer':
            user.is_volunteer = True
            message = 'User promoted to volunteer'
            # Create volunteer record if doesn't exist
            volunteer = Volunteer.query.filter_by(user_id=user.user_id).first()
            if not volunteer:
                volunteer = Volunteer(
                    user_id=user.user_id,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    email=user.email,
                    status='active'
                )
                db.session.add(volunteer)
        elif action == 'remove_volunteer':
            user.is_volunteer = False
            message = 'Volunteer privileges removed'
        else:
            return {'success': False, 'error': 'INVALID_ACTION', 'message': 'Invalid action'}

        db.session.commit()

        # Log action
        from app.models.audit_log import AuditLog
        audit = AuditLog(
            user_id=None,  # Will be set by current admin
            action=f'admin_{action}',
            resource_type='user',
            resource_id=str(user_id),
            new_values={'action': action, 'data': data}
        )
        db.session.add(audit)
        db.session.commit()

        return {
            'success': True,
            'message': message,
            'user': user.to_dict()
        }

    def export_system_data(self, export_type: str, start_date: str = None, end_date: str = None) -> dict:
        """Export system data for reporting"""
        data = {}

        if export_type == 'users' or export_type == 'all':
            query = User.query
            if start_date:
                query = query.filter(User.created_at >= start_date)
            if end_date:
                query = query.filter(User.created_at <= end_date)
            data['users'] = [u.to_dict() for u in query.all()]

        if export_type == 'donations' or export_type == 'all':
            query = Donation.query.filter_by(payment_status=PaymentStatus.COMPLETED)
            if start_date:
                query = query.filter(Donation.completed_at >= start_date)
            if end_date:
                query = query.filter(Donation.completed_at <= end_date)
            data['donations'] = [d.to_dict() for d in query.all()]

        if export_type == 'crises' or export_type == 'all':
            query = CrisisAlert.query
            if start_date:
                query = query.filter(CrisisAlert.detected_at >= start_date)
            if end_date:
                query = query.filter(CrisisAlert.detected_at <= end_date)
            data['crises'] = [c.to_dict() for c in query.all()]

        return {
            'success': True,
            'data': data,
            'exported_at': datetime.utcnow().isoformat(),
            'type': export_type
        }