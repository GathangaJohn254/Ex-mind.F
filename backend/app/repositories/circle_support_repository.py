"""
Circle Support Repository - Circle support database operations
"""
from typing import Optional, List, Dict, Any
from sqlalchemy import and_
from app.repositories.base_repository import BaseRepository
from app.models.circle_support import CircleSupport
from app.extensions import db

class CircleSupportRepository(BaseRepository[CircleSupport]):
    """Repository for CircleSupport model"""

    def __init__(self):
        super().__init__(CircleSupport)

    def get_circle_members(self, user_id: int) -> List[CircleSupport]:
        """Get all circle members for a user"""
        return self.get_all(user_id=user_id, is_active=True)

    def get_circles_user_belongs_to(self, user_id: int) -> List[CircleSupport]:
        """Get circles where user is a member"""
        return self.get_all(member_id=user_id, is_active=True)

    def get_member(self, user_id: int, member_id: int) -> Optional[CircleSupport]:
        """Get specific circle member"""
        return self.get_by(user_id=user_id, member_id=member_id)

    def get_by_invitation_token(self, token: str) -> Optional[CircleSupport]:
        """Get circle by invitation token"""
        return self.get_by(invitation_token=token)

    def get_emergency_contacts(self, user_id: int) -> List[CircleSupport]:
        """Get emergency contacts for a user"""
        return self.get_all(user_id=user_id, is_emergency_contact=True, is_active=True)

    def update_permissions(self, user_id: int, member_id: int, permissions: dict) -> Optional[CircleSupport]:
        """Update member permissions"""
        member = self.get_member(user_id, member_id)
        if member:
            member.update_permissions(permissions)
        return member

    def get_circle_activity(self, user_id: int, days: int = 7) -> List[Dict[str, Any]]:
        """Get recent activity from circle members"""
        from datetime import datetime, timedelta
        from app.models.daily_checkin import DailyCheckin

        members = self.get_circle_members(user_id)
        member_ids = [m.member_id for m in members]

        if not member_ids:
            return []

        start_date = datetime.utcnow() - timedelta(days=days)
        checkins = DailyCheckin.query.filter(
            DailyCheckin.user_id.in_(member_ids),
            DailyCheckin.created_at >= start_date
        ).order_by(desc(DailyCheckin.created_at)).all()

        return [c.to_dict() for c in checkins]