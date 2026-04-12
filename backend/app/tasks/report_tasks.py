"""
Report Tasks - Background report generation
"""
from datetime import datetime, timedelta
from app.tasks.celery_app import celery
from app.services.reporting_service import ReportingService
from app.services.email_service import EmailService
from app.models.user import User
from app.utils.logger import get_logger

logger = get_logger(__name__)

@celery.task(name='app.tasks.report_tasks.generate_daily_reports')
def generate_daily_reports():
    """Generate daily system reports"""
    yesterday = datetime.utcnow() - timedelta(days=1)
    start = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
    end = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    reporting_service = ReportingService()
    
    # Generate donation report
    donation_report = reporting_service.generate_donation_report(start, end)
    reporting_service.save_report(1, 'donation', donation_report, 'json')
    
    # Generate crisis report
    crisis_report = reporting_service.generate_crisis_report(start, end)
    reporting_service.save_report(1, 'crisis', crisis_report, 'json')
    
    # Generate user activity report
    user_report = reporting_service.generate_user_activity_report(start, end)
    reporting_service.save_report(1, 'user_activity', user_report, 'json')
    
    return {
        'date': yesterday.isoformat(),
        'reports_generated': 3
    }

@celery.task(name='app.tasks.report_tasks.generate_weekly_reports')
def generate_weekly_reports():
    """Generate weekly reports for admins"""
    week_ago = datetime.utcnow() - timedelta(days=7)
    start = week_ago.replace(hour=0, minute=0, second=0, microsecond=0)
    end = datetime.utcnow()
    
    reporting_service = ReportingService()
    
    # Generate comprehensive weekly report
    weekly_report = {
        'donation': reporting_service.generate_donation_report(start, end),
        'crisis': reporting_service.generate_crisis_report(start, end),
        'user_activity': reporting_service.generate_user_activity_report(start, end),
        'period': {'start': start.isoformat(), 'end': end.isoformat()}
    }
    
    # Save report
    reporting_service.save_report(1, 'weekly', weekly_report, 'json')
    
    # Send to admin emails
    admins = User.query.filter_by(is_admin=True).all()
    email_service = EmailService()
    
    for admin in admins:
        if admin.email:
            email_service.send_email(
                to=admin.email,
                subject="Weekly Ex-Mind Report",
                template="weekly_report",
                name=admin.first_name,
                report=weekly_report
            )
    
    return {'reports_sent': len(admins)}

@celery.task(name='app.tasks.report_tasks.generate_monthly_reports')
def generate_monthly_reports():
    """Generate monthly reports"""
    month_ago = datetime.utcnow() - timedelta(days=30)
    start = month_ago.replace(hour=0, minute=0, second=0, microsecond=0)
    end = datetime.utcnow()
    
    reporting_service = ReportingService()
    
    # Generate monthly report
    monthly_report = {
        'donation': reporting_service.generate_donation_report(start, end),
        'crisis': reporting_service.generate_crisis_report(start, end),
        'user_activity': reporting_service.generate_user_activity_report(start, end),
        'system_health': reporting_service.generate_system_health_report(),
        'period': {'start': start.isoformat(), 'end': end.isoformat()}
    }
    
    # Save report
    reporting_service.save_report(1, 'monthly', monthly_report, 'json')
    
    # Send to super admins
    admins = User.query.filter_by(is_admin=True).all()
    email_service = EmailService()
    
    for admin in admins:
        if admin.email:
            email_service.send_email(
                to=admin.email,
                subject="Monthly Ex-Mind Report",
                template="monthly_report",
                name=admin.first_name,
                report=monthly_report
            )
    
    return {'reports_sent': len(admins)}

@celery.task(name='app.tasks.report_tasks.generate_user_report')
def generate_user_report(user_id: int, start_date: str = None, end_date: str = None):
    """Generate personalized report for a user"""
    from app.services.analytics_service import AnalyticsService
    
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).isoformat()
    if not end_date:
        end_date = datetime.utcnow().isoformat()
    
    analytics_service = AnalyticsService()
    insights = analytics_service.get_user_insights(user_id)
    
    reporting_service = ReportingService()
    user = User.query.get(user_id)
    
    user_report = {
        'user': user.to_dict() if user else None,
        'period': {'start': start_date, 'end': end_date},
        'insights': insights,
        'generated_at': datetime.utcnow().isoformat()
    }
    
    # Save report
    result = reporting_service.save_report(user_id, 'user_report', user_report, 'json')
    
    # Email to user if requested
    if user and user.email:
        email_service = EmailService()
        email_service.send_email(
            to=user.email,
            subject="Your Personal Wellness Report",
            template="user_report",
            name=user.first_name,
            report=user_report
        )
    
    return {'user_id': user_id, 'report_generated': result.get('success', False)}

@celery.task(name='app.tasks.report_tasks.export_donor_report')
def export_donor_report(start_date: str, end_date: str, format: str = 'csv'):
    """Export donor report"""
    reporting_service = ReportingService()
    
    donation_report = reporting_service.generate_donation_report(
        datetime.fromisoformat(start_date),
        datetime.fromisoformat(end_date)
    )
    
    if format == 'csv':
        content = reporting_service.export_report_csv(donation_report)
        content_type = 'text/csv'
        extension = 'csv'
    else:
        content = reporting_service.export_report_json(donation_report)
        content_type = 'application/json'
        extension = 'json'
    
    return {
        'content': content.decode('utf-8') if isinstance(content, bytes) else content,
        'content_type': content_type,
        'filename': f"donor_report_{datetime.utcnow().strftime('%Y%m%d')}.{extension}"
    }