"""
Notification Service - Send notifications to users
"""
from datetime import datetime
from typing import List, Dict, Any, Optional
from flask import current_app

from app.extensions import db
from app.models.notification import Notification
from app.models.user import User
from app.utils.logger import get_logger
from app.tasks.email_tasks import send_email_notification
from app.tasks.sms_tasks import send_sms_notification

logger = get_logger(__name__)

class NotificationService:
    """Service for sending and managing notifications"""

    def __init__(self):
        self.app = current_app._get_current_object()

    def create_notification(self, user_id: int, notification_type: str,
                            title: str, message: str, action_url: str = None,
                            action_type: str = None, action_id: str = None,
                            priority: str = 'normal') -> Notification:
        """Create a notification"""
        try:
            notification = Notification(
                user_id=user_id,
                type=notification_type,
                title=title,
                message=message,
                action_url=action_url,
                action_type=action_type,
                action_id=action_id,
                priority=priority
            )
            
            db.session.add(notification)
            db.session.commit()
            
            logger.info(f"Notification created for user {user_id}: {title}")
            
            return notification
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to create notification: {str(e)}")
            raise

    def send_push_notification(self, user_id: int, title: str, body: str,
                               data: Dict = None) -> bool:
        """Send push notification (Firebase Cloud Messaging)"""
        try:
            user = User.query.get(user_id)
            if not user:
                return False
            
            # Get user's push token
            push_token = user.metadata.get('push_token')
            if not push_token:
                logger.warning(f"No push token for user {user_id}")
                return False
            
            # In production, use Firebase Admin SDK
            # For now, just log
            logger.info(f"Push notification to {user_id}: {title} - {body}")
            
            # Create in-app notification
            self.create_notification(
                user_id=user_id,
                notification_type='push',
                title=title,
                message=body,
                action_url=data.get('url') if data else None,
                priority='high' if data and data.get('urgent') else 'normal'
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send push notification: {str(e)}")
            return False

    def send_email_notification(self, user_id: int, subject: str,
                                template: str, **kwargs) -> bool:
        """Send email notification"""
        try:
            user = User.query.get(user_id)
            if not user or not user.email:
                return False
            
            # Check if user opted out of email notifications
            prefs = user.preferences.get('notifications', {}).get('email', {})
            if prefs.get('marketing', True) is False and 'marketing' in template:
                return False
            
            # Send async email
            send_email_notification.delay(
                email=user.email,
                subject=subject,
                template=template,
                name=user.first_name,
                **kwargs
            )
            
            # Create in-app notification
            self.create_notification(
                user_id=user_id,
                notification_type='email',
                title=subject,
                message=f"Check your email: {subject}",
                priority='normal'
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {str(e)}")
            return False

    def send_sms_notification(self, user_id: int, message: str) -> bool:
        """Send SMS notification"""
        try:
            user = User.query.get(user_id)
            if not user or not user.phone:
                return False
            
            # Check if user opted out of SMS notifications
            prefs = user.preferences.get('notifications', {}).get('sms', {})
            if prefs.get('marketing', True) is False:
                return False
            
            # Send async SMS
            send_sms_notification.delay(
                phone=user.phone,
                message=message
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send SMS notification: {str(e)}")
            return False

    def send_crisis_alert(self, alert_id: int, volunteer_id: int,
                          risk_level: str, user_id: int) -> bool:
        """Send crisis alert to volunteer"""
        try:
            volunteer = User.query.get(volunteer_id)
            user = User.query.get(user_id)
            
            if not volunteer or not user:
                return False
            
            message = f"CRISIS ALERT: {user.full_name} needs immediate support. Risk level: {risk_level}"
            
            # Send push notification
            self.send_push_notification(
                volunteer_id,
                f"Crisis Alert - {risk_level.upper()} Risk",
                message,
                data={'type': 'crisis', 'alert_id': alert_id, 'user_id': user_id}
            )
            
            # Send SMS if configured
            if volunteer.phone:
                self.send_sms_notification(volunteer_id, message[:160])
            
            # Send email
            self.send_email_notification(
                volunteer_id,
                f"Crisis Alert - {risk_level.upper()} Risk",
                "crisis_alert",
                alert_id=alert_id,
                risk_level=risk_level,
                user_name=user.full_name,
                user_phone=user.phone,
                user_email=user.email
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send crisis alert: {str(e)}")
            return False

    def send_booking_notification(self, user_id: int, action: str, session_info: Dict) -> bool:
        """Send booking-related notification"""
        try:
            if action == 'confirmation':
                subject = "Booking Confirmed"
                template = "booking_confirmation"
            elif action == 'reminder':
                subject = "Upcoming Session Reminder"
                template = "booking_reminder"
            elif action == 'cancellation':
                subject = "Booking Cancelled"
                template = "booking_cancelled"
            elif action == 'reschedule':
                subject = "Booking Rescheduled"
                template = "booking_rescheduled"
            else:
                return False
            
            return self.send_email_notification(
                user_id=user_id,
                subject=subject,
                template=template,
                **session_info
            )
            
        except Exception as e:
            logger.error(f"Failed to send booking notification: {str(e)}")
            return False

    def send_circle_invite(self, user_id: int, inviter_id: int, token: str) -> bool:
        """Send circle invitation"""
        try:
            user = User.query.get(user_id)
            inviter = User.query.get(inviter_id)
            
            if not user:
                return False
            
            subject = f"Circle Invitation from {inviter.full_name}"
            
            return self.send_email_notification(
                user_id=user_id,
                subject=subject,
                template="circle_invite",
                inviter_name=inviter.full_name,
                token=token
            )
            
        except Exception as e:
            logger.error(f"Failed to send circle invite: {str(e)}")
            return False

    def get_user_notifications(self, user_id: int, page: int = 1,
                               per_page: int = 20, unread_only: bool = False) -> Dict[str, Any]:
        """Get user's notifications"""
        try:
            query = Notification.query.filter_by(user_id=user_id)
            
            if unread_only:
                query = query.filter_by(read=False)
            
            paginated = query.order_by(Notification.created_at.desc()).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            unread_count = Notification.query.filter_by(
                user_id=user_id, read=False
            ).count()
            
            return {
                'success': True,
                'notifications': [n.to_dict() for n in paginated.items],
                'unread_count': unread_count,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': paginated.total,
                    'pages': paginated.pages
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get user notifications: {str(e)}")
            return {'success': False, 'error': str(e)}

    def mark_as_read(self, user_id: int, notification_ids: List[int]) -> Dict[str, Any]:
        """Mark notifications as read"""
        try:
            count = Notification.query.filter(
                Notification.user_id == user_id,
                Notification.notification_id.in_(notification_ids),
                Notification.read == False
            ).update({'read': True, 'read_at': datetime.utcnow()})
            
            db.session.commit()
            
            return {'success': True, 'marked': count}
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to mark notifications as read: {str(e)}")
            return {'success': False, 'error': str(e)}

    def mark_all_as_read(self, user_id: int) -> Dict[str, Any]:
        """Mark all notifications as read"""
        try:
            count = Notification.query.filter(
                Notification.user_id == user_id,
                Notification.read == False
            ).update({'read': True, 'read_at': datetime.utcnow()})
            
            db.session.commit()
            
            return {'success': True, 'marked': count}
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to mark all as read: {str(e)}")
            return {'success': False, 'error': str(e)}

    def get_unread_count(self, user_id: int) -> Dict[str, Any]:
        """Get unread notification count"""
        try:
            count = Notification.query.filter_by(
                user_id=user_id, read=False
            ).count()
            
            return {'success': True, 'count': count}
            
        except Exception as e:
            logger.error(f"Failed to get unread count: {str(e)}")
            return {'success': False, 'error': str(e)}

    def delete_notification(self, notification_id: int, user_id: int) -> Dict[str, Any]:
        """Delete a notification"""
        try:
            notification = Notification.query.filter_by(
                notification_id=notification_id,
                user_id=user_id
            ).first()
            
            if not notification:
                return {'success': False, 'error': 'Notification not found'}
            
            db.session.delete(notification)
            db.session.commit()
            
            return {'success': True}
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to delete notification: {str(e)}")
            return {'success': False, 'error': str(e)}