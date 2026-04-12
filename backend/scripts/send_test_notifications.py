"""
Send Test Notifications Script - Send test notifications to users
"""
import sys
import os
import argparse

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.services.notification_service import NotificationService
from app.models.user import User
from app.utils.logger import get_logger

logger = get_logger(__name__)

def send_test_push_notification(user_id, title, body):
    """Send test push notification"""
    with create_app().app_context():
        service = NotificationService()
        success = service.send_push_notification(user_id, title, body)
        
        if success:
            print(f"✓ Push notification sent to user {user_id}")
        else:
            print(f"✗ Failed to send push notification to user {user_id}")
        
        return success

def send_test_email(user_id, subject, template):
    """Send test email"""
    with create_app().app_context():
        service = NotificationService()
        success = service.send_email_notification(user_id, subject, template)
        
        if success:
            print(f"✓ Email sent to user {user_id}")
        else:
            print(f"✗ Failed to send email to user {user_id}")
        
        return success

def send_test_sms(user_id, message):
    """Send test SMS"""
    with create_app().app_context():
        service = NotificationService()
        success = service.send_sms_notification(user_id, message)
        
        if success:
            print(f"✓ SMS sent to user {user_id}")
        else:
            print(f"✗ Failed to send SMS to user {user_id}")
        
        return success

def send_test_crisis_alert(alert_id, volunteer_id, user_id):
    """Send test crisis alert"""
    with create_app().app_context():
        service = NotificationService()
        success = service.send_crisis_alert(alert_id, volunteer_id, 'high', user_id)
        
        if success:
            print(f"✓ Crisis alert sent to volunteer {volunteer_id}")
        else:
            print(f"✗ Failed to send crisis alert")
        
        return success

def send_test_booking_notification(user_id, action):
    """Send test booking notification"""
    with create_app().app_context():
        service = NotificationService()
        session_info = {
            'date': '2024-01-15',
            'time': '14:00',
            'mode': 'voice',
            'session_type': 'initial',
            'booking_reference': 'TEST123'
        }
        success = service.send_booking_notification(user_id, action, session_info)
        
        if success:
            print(f"✓ Booking {action} notification sent to user {user_id}")
        else:
            print(f"✗ Failed to send booking notification")
        
        return success

def list_users():
    """List users for testing"""
    with create_app().app_context():
        users = User.query.limit(10).all()
        print("\nAvailable users:")
        print("-" * 50)
        for user in users:
            print(f"  ID: {user.user_id} | Name: {user.full_name} | Email: {user.email}")
        print()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Send test notifications')
    parser.add_argument('--list-users', action='store_true', help='List available users')
    parser.add_argument('--push', nargs=3, metavar=('USER_ID', 'TITLE', 'BODY'), help='Send push notification')
    parser.add_argument('--email', nargs=3, metavar=('USER_ID', 'SUBJECT', 'TEMPLATE'), help='Send email')
    parser.add_argument('--sms', nargs=2, metavar=('USER_ID', 'MESSAGE'), help='Send SMS')
    parser.add_argument('--crisis', nargs=3, metavar=('ALERT_ID', 'VOLUNTEER_ID', 'USER_ID'), help='Send crisis alert')
    parser.add_argument('--booking', nargs=2, metavar=('USER_ID', 'ACTION'), help='Send booking notification (actions: confirmation, reminder, cancellation, reschedule)')
    
    args = parser.parse_args()
    
    if args.list_users:
        list_users()
    elif args.push:
        send_test_push_notification(int(args.push[0]), args.push[1], args.push[2])
    elif args.email:
        send_test_email(int(args.email[0]), args.email[1], args.email[2])
    elif args.sms:
        send_test_sms(int(args.sms[0]), args.sms[1])
    elif args.crisis:
        send_test_crisis_alert(int(args.crisis[0]), int(args.crisis[1]), int(args.crisis[2]))
    elif args.booking:
        send_test_booking_notification(int(args.booking[0]), args.booking[1])
    else:
        parser.print_help()