"""
User Service - User management operations
"""
from datetime import datetime
from sqlalchemy import desc

from app.extensions import db
from app.models.user import User
from app.models.profile import Profile
from app.models.user_preference import UserPreference
from app.utils.logger import get_logger
from app.utils.validators import validate_email, validate_phone_number
from app.constants.error_codes import ErrorCodes

logger = get_logger(__name__)

class UserService:
    """Service for user management operations"""

    def get_user_by_id(self, user_id: int) -> dict:
        """Get user by ID"""
        user = User.query.get(user_id)

        if not user:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'User not found'}

        return {'success': True, 'user': user.to_dict()}

    def get_user_by_email(self, email: str) -> dict:
        """Get user by email"""
        user = User.query.filter_by(email=email.lower()).first()

        if not user:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'User not found'}

        return {'success': True, 'user': user.to_dict()}

    def update_profile(self, user_id: int, data: dict) -> dict:
        """Update user profile"""
        try:
            user = User.query.get(user_id)
            if not user:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'User not found'}

            # Update user fields
            allowed_fields = ['first_name', 'last_name', 'gender', 'date_of_birth', 'photo_url']
            for field in allowed_fields:
                if field in data:
                    setattr(user, field, data[field])

            # Update profile
            profile = Profile.query.filter_by(user_id=user_id).first()
            if not profile:
                profile = Profile(user_id=user_id)
                db.session.add(profile)

            profile_fields = ['bio', 'occupation', 'company', 'location', 'timezone',
                              'emergency_contact_name', 'emergency_contact_phone',
                              'emergency_contact_relation', 'wellness_goals']
            for field in profile_fields:
                if field in data:
                    setattr(profile, field, data[field])

            db.session.commit()

            return {
                'success': True,
                'user': user.to_dict(),
                'profile': profile.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Profile update error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to update profile'}

    def update_preferences(self, user_id: int, preferences: dict) -> dict:
        """Update user preferences"""
        try:
            prefs = UserPreference.query.filter_by(user_id=user_id).first()
            if not prefs:
                prefs = UserPreference(user_id=user_id)
                db.session.add(prefs)

            # Update preferences
            for key, value in preferences.items():
                if hasattr(prefs, key):
                    setattr(prefs, key, value)
                elif key in ['notifications', 'privacy', 'ai_voice', 'accessibility', 'dashboard', 'content']:
                    prefs.update_preferences(key, value)

            db.session.commit()

            return {
                'success': True,
                'preferences': prefs.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Preferences update error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to update preferences'}

    def change_email(self, user_id: int, new_email: str, password: str) -> dict:
        """Change user email"""
        try:
            user = User.query.get(user_id)
            if not user:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'User not found'}

            # Verify password
            if not user.check_password(password):
                return {'success': False, 'error': 'INVALID_PASSWORD', 'message': 'Invalid password'}

            # Validate new email
            is_valid, validated_email = validate_email(new_email)
            if not is_valid:
                return {'success': False, 'error': 'INVALID_EMAIL', 'message': 'Invalid email address'}

            # Check if email already exists
            existing = User.query.filter_by(email=validated_email).first()
            if existing and existing.user_id != user_id:
                return {'success': False, 'error': 'EMAIL_EXISTS', 'message': 'Email already registered'}

            user.email = validated_email
            user.is_verified = False
            user.email_verified_at = None

            db.session.commit()

            return {
                'success': True,
                'message': 'Email updated. Please verify your new email.',
                'email': validated_email
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Email change error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to change email'}

    def change_phone(self, user_id: int, new_phone: str, password: str) -> dict:
        """Change user phone number"""
        try:
            user = User.query.get(user_id)
            if not user:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'User not found'}

            # Verify password
            if not user.check_password(password):
                return {'success': False, 'error': 'INVALID_PASSWORD', 'message': 'Invalid password'}

            # Validate phone
            is_valid, formatted_phone = validate_phone_number(new_phone, 'KE')
            if not is_valid:
                return {'success': False, 'error': 'INVALID_PHONE', 'message': 'Invalid phone number'}

            # Check if phone already exists
            existing = User.query.filter_by(phone=formatted_phone).first()
            if existing and existing.user_id != user_id:
                return {'success': False, 'error': 'PHONE_EXISTS', 'message': 'Phone number already registered'}

            user.phone = formatted_phone
            user.is_verified = False
            user.phone_verified_at = None

            db.session.commit()

            return {
                'success': True,
                'message': 'Phone number updated. Please verify your new number.',
                'phone': formatted_phone
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Phone change error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to change phone'}

    def get_user_stats(self, user_id: int) -> dict:
        """Get user statistics"""
        try:
            from app.models.mood import Mood
            from app.models.daily_checkin import DailyCheckin
            from app.models.journal import Journal
            from app.models.booking import Booking

            # Mood stats
            mood_count = Mood.query.filter_by(user_id=user_id).count()
            avg_mood = db.session.query(db.func.avg(Mood.overall_mood)).filter_by(user_id=user_id).scalar() or 0

            # Check-in stats
            checkin_count = DailyCheckin.query.filter_by(user_id=user_id).count()
            streak = DailyCheckin.query.filter_by(user_id=user_id).order_by(desc(DailyCheckin.checkin_date)).first()
            current_streak = 0
            if streak:
                current_streak = streak.streak_day

            # Journal stats
            journal_count = Journal.query.filter_by(user_id=user_id).count()

            # Booking stats
            session_count = Booking.query.filter_by(user_id=user_id).count()

            # Account age
            days_active = (datetime.utcnow() - user.created_at).days

            return {
                'success': True,
                'stats': {
                    'days_active': days_active,
                    'mood_entries': mood_count,
                    'avg_mood': round(float(avg_mood), 1) if avg_mood else 0,
                    'daily_checkins': checkin_count,
                    'current_streak': current_streak,
                    'journal_entries': journal_count,
                    'sessions_completed': session_count
                }
            }

        except Exception as e:
            logger.error(f"User stats error: {str(e)}")
            return {'success': False, 'error': 'STATS_FAILED', 'message': 'Failed to get user stats'}

    def get_all_users(self, page: int = 1, per_page: int = 20,
                      role: str = None, active_only: bool = True) -> dict:
        """Get all users (admin only)"""
        query = User.query

        if role == 'admin':
            query = query.filter_by(is_admin=True)
        elif role == 'volunteer':
            query = query.filter_by(is_volunteer=True)
        elif role == 'user':
            query = query.filter_by(is_admin=False, is_volunteer=False)

        if active_only:
            query = query.filter_by(is_active=True)

        paginated = query.order_by(desc(User.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'success': True,
            'users': [u.to_dict() for u in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def search_users(self, query_str: str, page: int = 1, per_page: int = 20) -> dict:
        """Search users by name or email"""
        search_term = f"%{query_str}%"

        users = User.query.filter(
            db.or_(
                User.first_name.ilike(search_term),
                User.last_name.ilike(search_term),
                User.email.ilike(search_term)
            )
        ).order_by(desc(User.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'success': True,
            'users': [u.to_dict() for u in users.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': users.total,
                'pages': users.pages
            },
            'query': query_str
        }

    def delete_account(self, user_id: int, password: str) -> dict:
        """Delete user account (soft delete)"""
        try:
            user = User.query.get(user_id)
            if not user:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'User not found'}

            # Verify password
            if not user.check_password(password):
                return {'success': False, 'error': 'INVALID_PASSWORD', 'message': 'Invalid password'}

            # Soft delete
            user.soft_delete()

            return {
                'success': True,
                'message': 'Account deleted successfully'
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Account deletion error: {str(e)}")
            return {'success': False, 'error': 'DELETE_FAILED', 'message': 'Failed to delete account'}