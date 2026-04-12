"""
Reminder tasks for daily check-ins and notifications
"""
from datetime import datetime, time, timedelta
from app.tasks.celery_app import celery
from app.extensions import db
from app.models.user import User
from app.models.daily_checkin import DailyCheckin
from app.models.notification import Notification
from app.services.notification_service import NotificationService
from app.services.email_service import EmailService
from app.services.sms_service import SMSService
from app.utils.logger import get_logger
import pytz

logger = get_logger(__name__)

@celery.task(name='app.tasks.reminder_tasks.send_daily_reminders')
def send_daily_reminders():
    """Send daily check-in reminders to users"""
    try:
        # Get users who haven't checked in today
        today = datetime.utcnow().date()
        
        users = User.query.filter(
            User.is_active == True,
            User.is_banned == False,
            User.preferences['notifications']['push']['daily_checkin'].astext == 'true'
        ).all()
        
        checked_in_users = db.session.query(DailyCheckin.user_id).filter(
            DailyCheckin.checkin_date == today
        ).all()
        checked_in_ids = [u[0] for u in checked_in_users]
        
        pending_users = [u for u in users if u.user_id not in checked_in_ids]
        
        notification_service = NotificationService()
        
        for user in pending_users:
            # Get user's preferred reminder time (default 9 AM)
            pref_time = user.preferences.get('content', {}).get('reminder_time', '09:00')
            
            # Check if it's time to send
            current_time = datetime.utcnow().time()
            reminder_time = datetime.strptime(pref_time, '%H:%M').time()
            
            # Send if within 30-minute window
            if abs((current_time.hour - reminder_time.hour) * 60 + 
                   (current_time.minute - reminder_time.minute)) <= 30:
                
                notification = Notification(
                    user_id=user.user_id,
                    type='checkin_reminder',
                    title="Time for Your Daily Check-in",
                    message="How are you feeling today? Take a moment to check in with yourself.",
                    action_url="/daily-checkin",
                    action_type="daily_checkin",
                    priority="normal"
                )
                db.session.add(notification)
                db.session.commit()
                
                # Send push notification
                notification_service.send_push_notification(
                    user_id=user.user_id,
                    title="Daily Check-in Reminder",
                    body="Take a moment to reflect on your day",
                    data={"type": "checkin", "url": "/daily-checkin"}
                )
        
        logger.info(f"Sent daily reminders to {len(pending_users)} users")
        return f"Sent {len(pending_users)} reminders"
        
    except Exception as e:
        logger.error(f"Failed to send daily reminders: {str(e)}")
        raise

@celery.task(name='app.tasks.reminder_tasks.send_booking_reminders')
def send_booking_reminders():
    """Send booking reminders for upcoming appointments"""
    try:
        from datetime import timedelta
        from app.models.booking import Booking
        
        # Get bookings in next 24 hours that haven't had reminders
        now = datetime.utcnow()
        tomorrow = now + timedelta(hours=24)
        
        bookings = Booking.query.filter(
            Booking.status == 'confirmed',
            Booking.scheduled_start.between(now, tomorrow),
            Booking.reminder_sent == False
        ).all()
        
        notification_service = NotificationService()
        
        for booking in bookings:
            hours_until = (booking.scheduled_start - now).total_seconds() / 3600
            
            # Send at 24 hours and 1 hour before
            if hours_until <= 24 and hours_until >= 23:
                # 24-hour reminder
                notification = Notification(
                    user_id=booking.user_id,
                    type='booking_reminder',
                    title="Upcoming Appointment Tomorrow",
                    message=f"You have a {booking.session_type} session tomorrow at {booking.scheduled_start.strftime('%H:%M')}",
                    action_url=f"/bookings/{booking.booking_id}",
                    action_type="booking"
                )
                db.session.add(notification)
                db.session.commit()
                
                notification_service.send_push_notification(
                    user_id=booking.user_id,
                    title="Appointment Tomorrow",
                    body=f"Your {booking.session_type} session is tomorrow at {booking.scheduled_start.strftime('%H:%M')}",
                    data={"type": "booking", "booking_id": booking.booking_id}
                )
                
                booking.send_reminder()
                
            elif hours_until <= 1 and hours_until >= 0.5:
                # 1-hour reminder
                notification = Notification(
                    user_id=booking.user_id,
                    type='booking_reminder',
                    title="Appointment in 1 Hour",
                    message=f"Your {booking.session_type} session starts in 1 hour at {booking.scheduled_start.strftime('%H:%M')}",
                    action_url=f"/bookings/{booking.booking_id}",
                    action_type="booking"
                )
                db.session.add(notification)
                db.session.commit()
                
                notification_service.send_push_notification(
                    user_id=booking.user_id,
                    title="Appointment in 1 Hour",
                    body=f"Your {booking.session_type} session starts at {booking.scheduled_start.strftime('%H:%M')}",
                    data={"type": "booking", "booking_id": booking.booking_id}
                )
                
                booking.send_reminder()
        
        logger.info(f"Sent booking reminders for {len(bookings)} bookings")
        return f"Sent {len(bookings)} reminders"
        
    except Exception as e:
        logger.error(f"Failed to send booking reminders: {str(e)}")
        raise

@celery.task(name='app.tasks.reminder_tasks.send_mood_reminders')
def send_mood_reminders():
    """Send mood tracking reminders"""
    try:
        from app.models.mood import Mood
        
        today = datetime.utcnow().date()
        
        users = User.query.filter(
            User.is_active == True,
            User.preferences['notifications']['push']['mood_reminder'].astext == 'true'
        ).all()
        
        logged_mood_users = db.session.query(Mood.user_id).filter(
            Mood.mood_date == today
        ).all()
        logged_ids = [u[0] for u in logged_mood_users]
        
        pending_users = [u for u in users if u.user_id not in logged_ids]
        
        notification_service = NotificationService()
        
        for user in pending_users[:500]:  # Limit to 500 per run
            notification = Notification(
                user_id=user.user_id,
                type='mood_reminder',
                title="How are you feeling?",
                message="Take a moment to log your mood for today.",
                action_url="/mood",
                action_type="mood",
                priority="low"
            )
            db.session.add(notification)
            db.session.commit()
            
            notification_service.send_push_notification(
                user_id=user.user_id,
                title="Mood Check-in",
                body="How are you feeling today?",
                data={"type": "mood", "url": "/mood"}
            )
        
        logger.info(f"Sent mood reminders to {len(pending_users[:500])} users")
        return f"Sent {len(pending_users[:500])} reminders"
        
    except Exception as e:
        logger.error(f"Failed to send mood reminders: {str(e)}")
        raise