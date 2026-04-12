"""
Email sending tasks
"""
from app.tasks.celery_app import celery
from app.services.email_service import EmailService
from app.utils.logger import get_logger

logger = get_logger(__name__)

@celery.task(name='app.tasks.email_tasks.send_welcome_email')
def send_welcome_email(user_id, email, name):
    """Send welcome email to new user"""
    try:
        email_service = EmailService()
        email_service.send_welcome_email(user_id, email, name)
        logger.info(f"Welcome email sent to {email}")
        return f"Welcome email sent to {email}"
    except Exception as e:
        logger.error(f"Failed to send welcome email to {email}: {str(e)}")
        raise

@celery.task(name='app.tasks.email_tasks.send_password_reset_email')
def send_password_reset_email(email, token):
    """Send password reset email"""
    try:
        email_service = EmailService()
        email_service.send_password_reset_email(email, token)
        logger.info(f"Password reset email sent to {email}")
        return f"Password reset email sent to {email}"
    except Exception as e:
        logger.error(f"Failed to send password reset email to {email}: {str(e)}")
        raise

@celery.task(name='app.tasks.email_tasks.send_donation_receipt')
def send_donation_receipt(donation_id, email, amount, receipt_number):
    """Send donation receipt email"""
    try:
        email_service = EmailService()
        email_service.send_donation_receipt(donation_id, email, amount, receipt_number)
        logger.info(f"Donation receipt sent to {email}")
        return f"Receipt sent to {email}"
    except Exception as e:
        logger.error(f"Failed to send receipt to {email}: {str(e)}")
        raise

@celery.task(name='app.tasks.email_tasks.send_booking_confirmation')
def send_booking_confirmation(booking_id, email, date_time, session_type):
    """Send booking confirmation email"""
    try:
        email_service = EmailService()
        email_service.send_booking_confirmation(booking_id, email, date_time, session_type)
        logger.info(f"Booking confirmation sent to {email}")
        return f"Confirmation sent to {email}"
    except Exception as e:
        logger.error(f"Failed to send confirmation to {email}: {str(e)}")
        raise

@celery.task(name='app.tasks.email_tasks.send_crisis_alert_email')
def send_crisis_alert_email(alert_id, volunteer_email, risk_level):
    """Send crisis alert email to volunteer"""
    try:
        email_service = EmailService()
        email_service.send_crisis_alert_email(alert_id, volunteer_email, risk_level)
        logger.info(f"Crisis alert email sent to {volunteer_email}")
        return f"Crisis alert sent to {volunteer_email}"
    except Exception as e:
        logger.error(f"Failed to send crisis alert to {volunteer_email}: {str(e)}")
        raise