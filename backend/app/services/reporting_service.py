"""
Reporting Service - Report generation
"""
from datetime import datetime, timedelta
from sqlalchemy import func, desc
import json
import csv
import io

from app.extensions import db
from app.models.user import User
from app.models.donation import Donation
from app.models.crisis_alert import CrisisAlert
from app.models.booking import Booking
from app.models.mood import Mood
from app.models.daily_checkin import DailyCheckin
from app.models.report import Report
from app.utils.logger import get_logger
from app.constants.payment_status import PaymentStatus
from app.constants.booking_status import BookingStatus

logger = get_logger(__name__)

class ReportingService:
    """Service for generating reports"""

    def generate_donation_report(self, start_date: datetime, end_date: datetime) -> dict:
        """Generate donation report"""
        donations = Donation.query.filter(
            Donation.completed_at.between(start_date, end_date),
            Donation.payment_status == PaymentStatus.COMPLETED
        ).all()

        # Calculate metrics
        total_amount = sum(float(d.amount) for d in donations)
        total_count = len(donations)

        # By purpose
        by_purpose = {}
        for donation in donations:
            purpose = donation.purpose
            by_purpose[purpose] = by_purpose.get(purpose, 0) + float(donation.amount)

        # By type (one-time, monthly)
        by_type = {}
        for donation in donations:
            type_name = donation.donation_type
            by_type[type_name] = by_type.get(type_name, 0) + float(donation.amount)

        # Daily breakdown
        daily = {}
        for donation in donations:
            date = donation.completed_at.date().isoformat()
            daily[date] = daily.get(date, 0) + float(donation.amount)

        return {
            'type': 'donation',
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'summary': {
                'total_amount': total_amount,
                'total_donations': total_count,
                'average_donation': total_amount / total_count if total_count > 0 else 0,
                'highest_donation': max([float(d.amount) for d in donations]) if donations else 0
            },
            'breakdown': {
                'by_purpose': by_purpose,
                'by_type': by_type,
                'daily': [{'date': date, 'amount': amount} for date, amount in sorted(daily.items())]
            },
            'donations': [d.to_dict() for d in donations]
        }

    def generate_crisis_report(self, start_date: datetime, end_date: datetime) -> dict:
        """Generate crisis report"""
        crises = CrisisAlert.query.filter(
            CrisisAlert.detected_at.between(start_date, end_date)
        ).all()

        # By risk level
        by_risk = {}
        for crisis in crises:
            level = crisis.risk_level
            by_risk[level] = by_risk.get(level, 0) + 1

        # Escalation stats
        escalated = sum(1 for c in crises if c.escalated)
        resolved = sum(1 for c in crises if c.resolved)

        # Average response time
        response_times = [c.volunteer_response_time for c in crises if c.volunteer_response_time]
        avg_response = sum(response_times) / len(response_times) if response_times else 0

        return {
            'type': 'crisis',
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'summary': {
                'total_crises': len(crises),
                'escalated': escalated,
                'escalation_rate': (escalated / len(crises) * 100) if crises else 0,
                'resolved': resolved,
                'resolution_rate': (resolved / len(crises) * 100) if crises else 0,
                'avg_response_time_seconds': round(avg_response, 1)
            },
            'breakdown': {
                'by_risk_level': by_risk
            },
            'crises': [c.to_dict() for c in crises]
        }

    def generate_user_activity_report(self, start_date: datetime, end_date: datetime) -> dict:
        """Generate user activity report"""
        # New users
        new_users = User.query.filter(
            User.created_at.between(start_date, end_date)
        ).count()

        # Active users (logged in during period)
        active_users = User.query.filter(
            User.last_login.between(start_date, end_date)
        ).count()

        # Mood entries
        mood_entries = Mood.query.filter(
            Mood.created_at.between(start_date, end_date)
        ).count()

        # Check-ins
        checkins = DailyCheckin.query.filter(
            DailyCheckin.created_at.between(start_date, end_date)
        ).count()

        # Sessions
        sessions = Booking.query.filter(
            Booking.completed_at.between(start_date, end_date),
            Booking.status == BookingStatus.COMPLETED
        ).count()

        return {
            'type': 'user_activity',
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'summary': {
                'new_users': new_users,
                'active_users': active_users,
                'mood_entries': mood_entries,
                'daily_checkins': checkins,
                'sessions_completed': sessions
            }
        }

    def generate_system_health_report(self) -> dict:
        """Generate system health report"""
        from app.services.admin_service import AdminService
        admin_service = AdminService()

        # Get user counts
        total_users = User.query.count()
        active_users = User.query.filter_by(is_active=True).count()
        volunteers = User.query.filter_by(is_volunteer=True).count()

        # Get donation stats
        total_donations = db.session.query(func.sum(Donation.amount)).filter_by(
            payment_status=PaymentStatus.COMPLETED
        ).scalar() or 0

        # Get crisis stats (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_crises = CrisisAlert.query.filter(
            CrisisAlert.detected_at >= thirty_days_ago
        ).count()

        # Get system health
        health = admin_service.get_system_health()

        return {
            'type': 'system_health',
            'timestamp': datetime.utcnow().isoformat(),
            'summary': {
                'total_users': total_users,
                'active_users': active_users,
                'volunteers': volunteers,
                'total_donations': float(total_donations),
                'crises_last_30_days': recent_crises
            },
            'system_health': health
        }

    def export_report_csv(self, report_data: dict) -> bytes:
        """Export report as CSV"""
        output = io.StringIO()
        writer = csv.writer(output)

        if report_data['type'] == 'donation':
            writer.writerow(['Donation ID', 'Amount', 'Currency', 'Purpose', 'Status', 'Date', 'Receipt'])
            for donation in report_data.get('donations', []):
                writer.writerow([
                    donation.get('donation_reference'),
                    donation.get('amount'),
                    donation.get('currency'),
                    donation.get('purpose'),
                    donation.get('payment_status'),
                    donation.get('completed_at'),
                    donation.get('receipt_number')
                ])

        elif report_data['type'] == 'crisis':
            writer.writerow(['Alert ID', 'Risk Level', 'Risk Score', 'Detected At', 'Escalated', 'Resolved', 'Response Time'])
            for crisis in report_data.get('crises', []):
                writer.writerow([
                    crisis.get('alert_reference'),
                    crisis.get('risk_level'),
                    crisis.get('risk_score'),
                    crisis.get('detected_at'),
                    crisis.get('escalated'),
                    crisis.get('resolved'),
                    crisis.get('volunteer_response_time')
                ])

        elif report_data['type'] == 'user_activity':
            writer.writerow(['Metric', 'Value'])
            writer.writerow(['New Users', report_data['summary']['new_users']])
            writer.writerow(['Active Users', report_data['summary']['active_users']])
            writer.writerow(['Mood Entries', report_data['summary']['mood_entries']])
            writer.writerow(['Daily Check-ins', report_data['summary']['daily_checkins']])
            writer.writerow(['Sessions Completed', report_data['summary']['sessions_completed']])

        elif report_data['type'] == 'system_health':
            writer.writerow(['Metric', 'Value'])
            writer.writerow(['Total Users', report_data['summary']['total_users']])
            writer.writerow(['Active Users', report_data['summary']['active_users']])
            writer.writerow(['Volunteers', report_data['summary']['volunteers']])
            writer.writerow(['Total Donations', report_data['summary']['total_donations']])
            writer.writerow(['Crises (30 days)', report_data['summary']['crises_last_30_days']])
            writer.writerow(['System Status', report_data['system_health']['status']])
            writer.writerow(['Database', report_data['system_health']['database']])
            writer.writerow(['Redis', report_data['system_health']['redis']])
            writer.writerow(['Celery', report_data['system_health']['celery']])

        return output.getvalue().encode('utf-8')

    def export_report_json(self, report_data: dict) -> bytes:
        """Export report as JSON"""
        return json.dumps(report_data, default=str).encode('utf-8')

    def save_report(self, user_id: int, report_type: str, report_data: dict,
                    format: str = 'json') -> dict:
        """Save generated report"""
        try:
            report = Report(
                generated_by=user_id,
                report_type=report_type,
                report_format=format,
                title=f"{report_type.replace('_', ' ').title()} Report",
                start_date=report_data.get('period', {}).get('start'),
                end_date=report_data.get('period', {}).get('end'),
                summary=report_data.get('summary', {}),
                metrics=report_data.get('breakdown', {}),
                status='completed'
            )
            report.generate_report_reference()

            # Generate file
            if format == 'csv':
                file_content = self.export_report_csv(report_data)
                filename = f"{report_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
            else:
                file_content = self.export_report_json(report_data)
                filename = f"{report_type}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"

            # Save file (mock - would save to storage in production)
            report.file_name = filename
            report.file_size = len(file_content)
            report.completed_at = datetime.utcnow()

            db.session.add(report)
            db.session.commit()

            return {
                'success': True,
                'report': report.to_dict(),
                'file': file_content
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Save report error: {str(e)}")
            return {'success': False, 'error': 'SAVE_FAILED', 'message': 'Failed to save report'}