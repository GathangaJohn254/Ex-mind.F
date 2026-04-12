"""
Circle Support Service - Manage support circles
"""
from datetime import datetime, timedelta
import secrets
from sqlalchemy import or_

from app.extensions import db
from app.models.circle_support import CircleSupport
from app.models.user import User
from app.models.notification import Notification
from app.services.notification_service import NotificationService
from app.utils.logger import get_logger

logger = get_logger(__name__)

class CircleSupportService:
    """Service for circle support operations"""

    def __init__(self):
        self.notification_service = NotificationService()

    def invite_member(self, user_id: int, member_email: str,
                      relationship: str = 'friend', nickname: str = None) -> dict:
        """Invite a member to support circle"""
        try:
            # Find member by email
            member = User.query.filter_by(email=member_email).first()

            if not member:
                return {'success': False, 'error': 'USER_NOT_FOUND', 'message': 'User not found'}

            if member.user_id == user_id:
                return {'success': False, 'error': 'SELF_INVITE', 'message': 'Cannot invite yourself'}

            # Check if already in circle
            existing = CircleSupport.query.filter_by(
                user_id=user_id,
                member_id=member.user_id
            ).first()

            if existing:
                if existing.is_active:
                    return {'success': False, 'error': 'ALREADY_MEMBER', 'message': 'User is already in your circle'}
                else:
                    # Reactivate
                    existing.is_active = True
                    existing.is_verified = True
                    existing.updated_at = datetime.utcnow()
                    db.session.commit()
                    return {
                        'success': True,
                        'message': 'Member reactivated',
                        'circle': existing.to_dict()
                    }

            # Create invitation
            circle = CircleSupport(
                user_id=user_id,
                member_id=member.user_id,
                relationship=relationship,
                nickname=nickname
            )
            circle.generate_invitation_token()

            db.session.add(circle)
            db.session.commit()

            # Send invitation notification
            self.notification_service.send_circle_invite(
                member.user_id,
                user_id,
                circle.invitation_token
            )

            logger.info(f"Circle invite sent: {user_id} -> {member.user_id}")

            return {
                'success': True,
                'message': 'Invitation sent',
                'circle': circle.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Circle invite error: {str(e)}")
            return {'success': False, 'error': 'INVITE_FAILED', 'message': 'Failed to send invitation'}

    def accept_invitation(self, member_id: int, token: str) -> dict:
        """Accept circle invitation"""
        try:
            circle = CircleSupport.query.filter_by(
                invitation_token=token,
                member_id=member_id
            ).first()

            if not circle:
                return {'success': False, 'error': 'INVALID_TOKEN', 'message': 'Invalid invitation token'}

            if circle.invitation_expires_at and circle.invitation_expires_at < datetime.utcnow():
                return {'success': False, 'error': 'EXPIRED', 'message': 'Invitation has expired'}

            circle.accept_invitation()
            db.session.commit()

            # Notify the user who sent invitation
            self.notification_service.send_notification(
                circle.user_id,
                'circle_joined',
                f"{circle.member.full_name} has joined your support circle"
            )

            return {
                'success': True,
                'message': 'Invitation accepted',
                'circle': circle.to_dict()
            }

        except Exception as e:
            logger.error(f"Accept invitation error: {str(e)}")
            return {'success': False, 'error': 'ACCEPT_FAILED', 'message': 'Failed to accept invitation'}

    def remove_member(self, user_id: int, member_id: int) -> dict:
        """Remove member from support circle"""
        try:
            circle = CircleSupport.query.filter_by(
                user_id=user_id,
                member_id=member_id
            ).first()

            if not circle:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Member not found in your circle'}

            db.session.delete(circle)
            db.session.commit()

            # Notify removed member
            self.notification_service.send_notification(
                member_id,
                'circle_removed',
                f"You have been removed from {User.query.get(user_id).full_name}'s support circle"
            )

            return {
                'success': True,
                'message': 'Member removed'
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Remove member error: {str(e)}")
            return {'success': False, 'error': 'REMOVE_FAILED', 'message': 'Failed to remove member'}

    def get_circle(self, user_id: int) -> dict:
        """Get user's support circle"""
        try:
            circles = CircleSupport.query.filter_by(
                user_id=user_id,
                is_active=True
            ).all()

            # Get also circles where user is a member
            member_of = CircleSupport.query.filter_by(
                member_id=user_id,
                is_active=True
            ).all()

            return {
                'success': True,
                'my_circle': [c.to_dict() for c in circles],
                'member_of': [c.to_dict() for c in member_of]
            }

        except Exception as e:
            logger.error(f"Get circle error: {str(e)}")
            return {'success': False, 'error': 'GET_FAILED', 'message': 'Failed to get circle'}

    def update_permissions(self, user_id: int, member_id: int, permissions: dict) -> dict:
        """Update member permissions"""
        try:
            circle = CircleSupport.query.filter_by(
                user_id=user_id,
                member_id=member_id
            ).first()

            if not circle:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Member not found'}

            circle.update_permissions(permissions)

            return {
                'success': True,
                'message': 'Permissions updated',
                'circle': circle.to_dict()
            }

        except Exception as e:
            logger.error(f"Update permissions error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to update permissions'}

    def share_with_circle(self, user_id: int, resource_type: str,
                          resource_id: int, share_with: list) -> dict:
        """Share resource with circle members"""
        try:
            # Get circle members
            circle = CircleSupport.query.filter_by(user_id=user_id, is_active=True).all()
            member_ids = [c.member_id for c in circle]

            # Filter to those with permission
            allowed_members = []
            for member_id in share_with:
                if member_id in member_ids:
                    circle_member = next(c for c in circle if c.member_id == member_id)
                    if circle_member.permissions.get(f'view_{resource_type}', False):
                        allowed_members.append(member_id)

            # Create notifications
            for member_id in allowed_members:
                self.notification_service.send_notification(
                    member_id,
                    f'circle_share_{resource_type}',
                    f"{User.query.get(user_id).full_name} shared a {resource_type} with you",
                    data={'resource_type': resource_type, 'resource_id': resource_id}
                )

            return {
                'success': True,
                'shared_with': allowed_members
            }

        except Exception as e:
            logger.error(f"Share with circle error: {str(e)}")
            return {'success': False, 'error': 'SHARE_FAILED', 'message': 'Failed to share'}

    def get_circle_activity(self, user_id: int, limit: int = 20) -> dict:
        """Get recent activity from circle members"""
        try:
            # Get member IDs
            circles = CircleSupport.query.filter_by(user_id=user_id, is_active=True).all()
            member_ids = [c.member_id for c in circles]

            # Get recent check-ins from members
            from app.models.daily_checkin import DailyCheckin
            recent_checkins = DailyCheckin.query.filter(
                DailyCheckin.user_id.in_(member_ids),
                DailyCheckin.completed_at >= (datetime.utcnow() - timedelta(days=7))
            ).order_by(DailyCheckin.completed_at.desc()).limit(limit).all()

            # Get recent journals (if permitted)
            from app.models.journal import Journal
            recent_journals = []
            for checkin in recent_checkins:
                journal = Journal.query.filter_by(
                    user_id=checkin.user_id,
                    created_at=checkin.created_at
                ).first()
                if journal:
                    recent_journals.append(journal)

            return {
                'success': True,
                'activity': {
                    'checkins': [c.to_dict() for c in recent_checkins],
                    'journals': [j.to_dict() for j in recent_journals]
                }
            }

        except Exception as e:
            logger.error(f"Get circle activity error: {str(e)}")
            return {'success': False, 'error': 'GET_FAILED', 'message': 'Failed to get activity'}