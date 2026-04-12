"""
Email Service - Email sending
"""
from flask import current_app, render_template
from flask_mail import Message
from threading import Thread

from app.extensions import mail
from app.utils.logger import get_logger

logger = get_logger(__name__)

class EmailService:
    """Service for sending emails"""

    def send_email_async(self, app, msg):
        """Send email asynchronously"""
        with app.app_context():
            mail.send(msg)

    def send_email(self, to, subject, template, **kwargs):
        """Send email using template"""
        try:
            app = current_app._get_current_object()

            # Render HTML content
            html_content = render_template(f'emails/{template}.html', **kwargs)

            # Create message
            msg = Message(
                subject=subject,
                recipients=[to],
                html=html_content,
                sender=current_app.config.get('MAIL_DEFAULT_SENDER')
            )

            # Send async
            Thread(target=self.send_email_async, args=(app, msg)).start()

            logger.info(f"Email sent to {to}: {subject}")
            return True

        except Exception as e:
            logger.error(f"Email sending error: {str(e)}")
            return False

    def send_welcome_email(self, user_id: int, email: str, name: str) -> bool:
        """Send welcome email to new user"""
        return self.send_email(
            to=email,
            subject="Welcome to Ex-Mind!",
            template="welcome",
            name=name,
            user_id=user_id
        )

    def send_password_reset_email(self, email: str, token: str) -> bool:
        """Send password reset email"""
        reset_url = f"{current_app.config.get('APP_URL')}/reset-password?token={token}"
        return self.send_email(
            to=email,
            subject="Reset Your Password",
            template="password_reset",
            reset_url=reset_url
        )

    def send_donation_receipt(self, donation_id: int, email: str,
                              amount: float, receipt_number: str) -> bool:
        """Send donation receipt email"""
        return self.send_email(
            to=email,
            subject=f"Donation Receipt - {receipt_number}",
            template="donation_receipt",
            donation_id=donation_id,
            amount=amount,
            receipt_number=receipt_number
        )

    def send_booking_confirmation(self, booking_id: int, email: str,
                                  date_time: str, session_type: str) -> bool:
        """Send booking confirmation email"""
        return self.send_email(
            to=email,
            subject=f"Booking Confirmation - {session_type} Session",
            template="booking_confirmation",
            booking_id=booking_id,
            date_time=date_time,
            session_type=session_type
        )

    def send_crisis_alert_email(self, alert_id: int, volunteer_email: str,
                                risk_level: str) -> bool:
        """Send crisis alert email to volunteer"""
        return self.send_email(
            to=volunteer_email,
            subject=f"Crisis Alert - {risk_level.upper()} Risk",
            template="crisis_alert",
            alert_id=alert_id,
            risk_level=risk_level
        )

    def send_daily_reminder(self, user_id: int, email: str, name: str) -> bool:
        """Send daily check-in reminder email"""
        checkin_url = f"{current_app.config.get('APP_URL')}/daily-checkin"
        return self.send_email(
            to=email,
            subject="Time for Your Daily Check-in",
            template="daily_reminder",
            name=name,
            checkin_url=checkin_url
        )