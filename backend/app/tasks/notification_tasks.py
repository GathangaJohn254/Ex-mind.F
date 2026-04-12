"""
Notification Tasks - Async notification sending
"""
from app.tasks.celery_app import celery
from app.services.notification_service import NotificationService
from app.services.email_service import EmailService
from app.services.sms_service import SMSService
from app.utils.logger import get_logger

logger = get_logger(__name__)

@celery.task(name='app.tasks.notification_tasks.send_push_notification')
def send_push_notification(user_id: int, title: str, body: str, data: dict = None):
    """Send push notification asynchronously"""
    try:
        service = NotificationService()
        service.send_push_notification(user_id, title, body, data)
        logger.info(f"Push notification sent to user {user_id}: {title}")
        return True
    except Exception as e:
        logger.error(f"Failed to send push notification: {str(e)}")
        return False

@celery.task(name='app.tasks.notification_tasks.send_email_notification')
def send_email_notification(email: str, subject: str, template: str, **kwargs):
    """Send email notification asynchronously"""
    try:
        service = EmailService()
        service.send_email(email, subject, template, **kwargs)
        logger.info(f"Email sent to {email}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        return False

@celery.task(name='app.tasks.notification_tasks.send_sms_notification')
def send_sms_notification(phone: str, message: str):
    """Send SMS notification asynchronously"""
    try:
        service = SMSService()
        service.send_sms(phone, message)
        logger.info(f"SMS sent to {phone}")
        return True
    except Exception as e:
        logger.error(f"Failed to send SMS: {str(e)}")
        return False

@celery.task(name='app.tasks.notification_tasks.send_bulk_notifications')
def send_bulk_notifications(user_ids: list, title: str, body: str):
    """Send bulk notifications"""
    success_count = 0
    for user_id in user_ids:
        result = send_push_notification.delay(user_id, title, body)
        if result:
            success_count += 1
    return {'sent': success_count, 'total': len(user_ids)}

@celery.task(name='app.tasks.notification_tasks.send_booking_reminders')
def send_booking_reminders():
    """Send booking reminders for upcoming sessions"""
    from datetime import datetime, timedelta
    from app.models.booking import Booking
    from app.extensions import db
    
    now = datetime.utcnow()
    upcoming = now + timedelta(hours=24)
    
    bookings = Booking.query.filter(
        Booking.scheduled_start.between(now, upcoming),
        Booking.status == 'confirmed',
        Booking.reminder_sent == False
    ).all()
    
    for booking in bookings:
        # Send reminder
        send_push_notification.delay(
            booking.user_id,
            "Upcoming Session Reminder",
            f"Your {booking.session_type} session is in {int((booking.scheduled_start - now).total_seconds() / 3600)} hours"
        )
        booking.reminder_sent = True
        db.session.commit()
    
    return {'reminders_sent': len(bookings)}

@celery.task(name='app.tasks.notification_tasks.send_daily_checkin_reminders')
def send_daily_checkin_reminders():
    """Send daily check-in reminders to users"""
    from datetime import datetime, date
    from app.models.user import User
    from app.models.daily_checkin import DailyCheckin
    
    today = date.today()
    
    users = User.query.filter_by(is_active=True, is_banned=False).all()
    
    # Get users who haven't checked in today
    checked_in = set(
        c.user_id for c in DailyCheckin.query.filter_by(checkin_date=today).all()
    )
    
    pending_users = [u for u in users if u.user_id not in checked_in]
    
    for user in pending_users[:100]:  # Limit to 100 per run
        # Check user's preferred reminder time
        reminder_time = user.preferences.get('content', {}).get('reminder_time', '09:00')
        current_hour = datetime.utcnow().hour
        
        # Simple check - send if hour matches reminder hour
        if int(reminder_time.split(':')[0]) == current_hour:
            send_push_notification.delay(
                user.user_id,
                "Daily Check-in Reminder",
                "How are you feeling today? Take a moment to check in with yourself."
            )
    
    return {'reminders_sent': len(pending_users[:100])}

@celery.task(name='app.tasks.notification_tasks.send_crisis_alerts')
def send_crisis_alerts(alert_id: int, user_id: int, risk_level: str, volunteer_ids: list):
    """Send crisis alerts to volunteers"""
    # Send to volunteers
    for volunteer_id in volunteer_ids:
        send_push_notification.delay(
            volunteer_id,
            f"Crisis Alert - {risk_level.upper()} Risk",
            f"Immediate support needed for user. Risk level: {risk_level}"
        )
    
    # Send SMS to emergency contacts
    from app.models.user import User
    from app.models.profile import Profile
    
    user = User.query.get(user_id)
    if user:
        profile = Profile.query.filter_by(user_id=user_id).first()
        if profile and profile.emergency_contact_phone:
            send_sms_notification.delay(
                profile.emergency_contact_phone,
                f"CRISIS ALERT: {user.full_name} needs immediate support. Please check on them."
            )
    
    return {'alerts_sent': len(volunteer_ids)}