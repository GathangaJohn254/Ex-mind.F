"""
SMS Service - SMS sending via Twilio
"""
from flask import current_app
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

from app.utils.logger import get_logger

logger = get_logger(__name__)

class SMSService:
    """Service for sending SMS messages"""

    def __init__(self):
        self.client = None
        self.from_number = None
        self._init_client()

    def _init_client(self):
        """Initialize Twilio client"""
        try:
            account_sid = current_app.config.get('TWILIO_ACCOUNT_SID')
            auth_token = current_app.config.get('TWILIO_AUTH_TOKEN')
            self.from_number = current_app.config.get('TWILIO_PHONE_NUMBER')

            if account_sid and auth_token:
                self.client = Client(account_sid, auth_token)
                logger.info("SMS service initialized")
        except Exception as e:
            logger.error(f"SMS service initialization error: {str(e)}")

    def send_sms(self, to: str, message: str) -> bool:
        """Send an SMS message"""
        if not self.client:
            logger.warning("SMS client not initialized")
            return False

        try:
            # Format phone number
            if not to.startswith('+'):
                to = '+' + to if to[0] != '0' else '+254' + to[1:]

            message = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to
            )

            logger.info(f"SMS sent to {to}: {message.sid}")
            return True

        except TwilioRestException as e:
            logger.error(f"Twilio error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"SMS sending error: {str(e)}")
            return False

    def send_verification_code(self, phone: str, code: str) -> bool:
        """Send verification code via SMS"""
        message = f"Your Ex-Mind verification code is: {code}. Valid for 10 minutes."
        return self.send_sms(phone, message)

    def send_crisis_alert(self, phone: str, user_name: str = None) -> bool:
        """Send crisis alert SMS"""
        if user_name:
            message = f"ALERT: {user_name} needs immediate support. Please check on them."
        else:
            message = "ALERT: A crisis has been detected. Immediate support needed."

        return self.send_sms(phone, message)

    def send_booking_reminder(self, phone: str, session_type: str, time: str) -> bool:
        """Send booking reminder SMS"""
        message = f"Reminder: Your {session_type} session is at {time}. Reply HELP for support."
        return self.send_sms(phone, message)

    def send_donation_receipt_sms(self, phone: str, amount: float, receipt: str) -> bool:
        """Send donation receipt via SMS"""
        message = f"Thank you for your donation of KES {amount}. Receipt: {receipt}"
        return self.send_sms(phone, message)

    def send_daily_checkin_reminder(self, phone: str) -> bool:
        """Send daily check-in reminder SMS"""
        message = "Time for your daily check-in! How are you feeling today? https://ex-mind.health/checkin"
        return self.send_sms(phone, message)

    def send_welcome_sms(self, phone: str, name: str) -> bool:
        """Send welcome SMS"""
        message = f"Welcome to Ex-Mind, {name}! We're here to support your mental wellness journey."
        return self.send_sms(phone, message)