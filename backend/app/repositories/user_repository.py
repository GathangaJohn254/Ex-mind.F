"""
User Repository - User-specific database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import func, desc
from app.repositories.base_repository import BaseRepository
from app.models.user import User
from app.extensions import db

class UserRepository(BaseRepository[User]):
    """Repository for User model"""

    def __init__(self):
        super().__init__(User)

    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        return self.get_by(email=email)

    def find_by_phone(self, phone: str) -> Optional[User]:
        """Find user by phone"""
        return self.get_by(phone=phone)

    def get_active_users(self, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get active users"""
        return self.get_paginated(page=page, per_page=per_page, is_active=True)

    def get_users_by_role(self, role: str, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get users by role"""
        if role == 'admin':
            return self.get_paginated(page=page, per_page=per_page, is_admin=True)
        elif role == 'volunteer':
            return self.get_paginated(page=page, per_page=per_page, is_volunteer=True)
        else:
            return self.get_paginated(page=page, per_page=per_page, is_admin=False, is_volunteer=False)

    def search_users(self, query: str, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Search users by name or email"""
        search_term = f"%{query}%"
        query_obj = User.query.filter(
            db.or_(
                User.first_name.ilike(search_term),
                User.last_name.ilike(search_term),
                User.email.ilike(search_term)
            )
        )
        paginated = query_obj.order_by(desc(User.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        """Get user statistics"""
        from app.models.mood import Mood
        from app.models.daily_checkin import DailyCheckin
        from app.models.journal import Journal
        from app.models.booking import Booking

        user = self.get(user_id)
        if not user:
            return {}

        mood_count = Mood.query.filter_by(user_id=user_id).count()
        avg_mood = db.session.query(func.avg(Mood.overall_mood)).filter_by(user_id=user_id).scalar() or 0
        checkin_count = DailyCheckin.query.filter_by(user_id=user_id).count()
        journal_count = Journal.query.filter_by(user_id=user_id).count()
        session_count = Booking.query.filter_by(user_id=user_id).count()

        return {
            'mood_entries': mood_count,
            'avg_mood': round(float(avg_mood), 1),
            'daily_checkins': checkin_count,
            'journal_entries': journal_count,
            'sessions_completed': session_count,
            'days_active': (datetime.utcnow() - user.created_at).days
        }

    def update_last_login(self, user_id: int) -> None:
        """Update user's last login time"""
        self.update(user_id, last_login=datetime.utcnow())

    def increment_failed_attempts(self, user_id: int) -> int:
        """Increment failed login attempts"""
        user = self.get(user_id)
        if user:
            if 'failed_attempts' not in user.metadata:
                user.metadata['failed_attempts'] = 0
            user.metadata['failed_attempts'] += 1
            user.metadata['last_failed_attempt'] = datetime.utcnow().isoformat()
            db.session.commit()
            return user.metadata['failed_attempts']
        return 0

    def reset_failed_attempts(self, user_id: int) -> None:
        """Reset failed login attempts"""
        user = self.get(user_id)
        if user and 'failed_attempts' in user.metadata:
            user.metadata['failed_attempts'] = 0
            db.session.commit()