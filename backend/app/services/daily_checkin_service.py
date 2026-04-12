"""
Daily Check-in Service - Daily wellness tracking
"""
from datetime import datetime, date, timedelta
from sqlalchemy import func

from app.extensions import db
from app.models.daily_checkin import DailyCheckin
from app.models.user import User
from app.models.profile import Profile
from app.services.notification_service import NotificationService
from app.utils.logger import get_logger

logger = get_logger(__name__)

class DailyCheckinService:
    """Service for daily check-in operations"""

    def __init__(self):
        self.notification_service = NotificationService()

    def create_checkin(self, user_id: int, data: dict) -> dict:
        """Create or update daily check-in"""
        try:
            checkin_date = data.get('date', date.today())

            # Check if check-in already exists for today
            existing = DailyCheckin.query.filter_by(
                user_id=user_id,
                checkin_date=checkin_date
            ).first()

            if existing:
                # Update existing
                for key, value in data.items():
                    if hasattr(existing, key) and key not in ['checkin_id', 'user_id', 'checkin_date']:
                        setattr(existing, key, value)
                existing.completed = True
                existing.completed_at = datetime.utcnow()
                checkin = existing
            else:
                # Create new
                checkin = DailyCheckin(
                    user_id=user_id,
                    checkin_date=checkin_date,
                    **{k: v for k, v in data.items() if k not in ['user_id', 'checkin_date']}
                )

            db.session.add(checkin)
            db.session.commit()

            # Update user streak
            self._update_streak(user_id, checkin_date)

            # Check for risk
            if checkin.risk_score and checkin.risk_score > 0.5:
                self._handle_risk_checkin(user_id, checkin)

            logger.info(f"Check-in created for user {user_id} on {checkin_date}")

            return {
                'success': True,
                'checkin': checkin.to_dict(),
                'wellness_score': checkin.calculate_wellness_score()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Check-in creation error: {str(e)}")
            return {'success': False, 'error': 'CREATE_FAILED', 'message': 'Failed to create check-in'}

    def _update_streak(self, user_id: int, checkin_date: date) -> None:
        """Update user's check-in streak"""
        profile = Profile.query.filter_by(user_id=user_id).first()

        if profile:
            profile.update_streak(checkin_date)

    def _handle_risk_checkin(self, user_id: int, checkin: DailyCheckin) -> None:
        """Handle high-risk check-in"""
        from app.services.crisis_detection_service import CrisisDetectionService
        crisis_service = CrisisDetectionService()

        # Create crisis alert
        crisis_service.create_alert(
            user_id=user_id,
            source='daily_checkin',
            risk_score=checkin.risk_score,
            context={'checkin_id': checkin.checkin_id, 'data': checkin.to_dict()}
        )

        # Notify support circle
        from app.services.circle_support_service import CircleSupportService
        circle_service = CircleSupportService()
        circle = circle_service.get_circle(user_id)

        for member in circle.get('my_circle', []):
            if member.get('permissions', {}).get('receive_crisis_alerts', False):
                self.notification_service.send_notification(
                    member['member_id'],
                    'circle_crisis_alert',
                    f"{User.query.get(user_id).full_name} may need support. Check in with them."
                )

    def get_checkin(self, user_id: int, checkin_date: date = None) -> dict:
        """Get check-in for a specific date"""
        if not checkin_date:
            checkin_date = date.today()

        checkin = DailyCheckin.query.filter_by(
            user_id=user_id,
            checkin_date=checkin_date
        ).first()

        return {
            'success': True,
            'checkin': checkin.to_dict() if checkin else None,
            'has_checkin': checkin is not None
        }

    def get_checkin_history(self, user_id: int, days: int = 30) -> dict:
        """Get check-in history for user"""
        start_date = date.today() - timedelta(days=days)

        checkins = DailyCheckin.query.filter(
            DailyCheckin.user_id == user_id,
            DailyCheckin.checkin_date >= start_date
        ).order_by(DailyCheckin.checkin_date).all()

        # Get statistics
        wellness_scores = [c.calculate_wellness_score() for c in checkins if c.calculate_wellness_score()]
        avg_wellness = sum(wellness_scores) / len(wellness_scores) if wellness_scores else 0

        # Get streak
        profile = Profile.query.filter_by(user_id=user_id).first()
        current_streak = profile.current_streak if profile else 0

        return {
            'success': True,
            'history': [c.to_dict() for c in checkins],
            'statistics': {
                'total_checkins': len(checkins),
                'average_wellness': round(avg_wellness, 2),
                'current_streak': current_streak,
                'longest_streak': profile.longest_streak if profile else 0
            }
        }

    def get_weekly_summary(self, user_id: int) -> dict:
        """Get weekly check-in summary"""
        end_date = date.today()
        start_date = end_date - timedelta(days=7)

        checkins = DailyCheckin.query.filter(
            DailyCheckin.user_id == user_id,
            DailyCheckin.checkin_date.between(start_date, end_date)
        ).all()

        # Calculate trends
        wellness_trend = []
        for day in range(7):
            checkin_date = start_date + timedelta(days=day)
            checkin = next((c for c in checkins if c.checkin_date == checkin_date), None)
            wellness_trend.append({
                'date': checkin_date.isoformat(),
                'wellness': checkin.calculate_wellness_score() if checkin else None,
                'mood': checkin.mood_rating if checkin else None,
                'sleep': checkin.sleep_quality if checkin else None
            })

        # Generate insights
        insights = []
        if len(checkins) >= 5:
            avg_mood = sum(c.mood_rating for c in checkins if c.mood_rating) / len([c for c in checkins if c.mood_rating])
            if avg_mood and avg_mood < 5:
                insights.append("Your mood has been below average this week. Consider reaching out for support.")

        return {
            'success': True,
            'summary': {
                'period': {'start': start_date.isoformat(), 'end': end_date.isoformat()},
                'checkins_completed': len(checkins),
                'wellness_trend': wellness_trend,
                'insights': insights
            }
        }

    def send_reminder(self, user_id: int) -> dict:
        """Send daily check-in reminder to user"""
        # Check if already checked in today
        existing = DailyCheckin.query.filter_by(
            user_id=user_id,
            checkin_date=date.today()
        ).first()

        if existing:
            return {'success': True, 'message': 'Already checked in today'}

        # Send notification
        self.notification_service.send_push_notification(
            user_id,
            "Time for Your Daily Check-in",
            "How are you feeling today? Take a moment to check in with yourself.",
            data={"type": "daily_checkin", "url": "/daily-checkin"}
        )

        return {'success': True, 'message': 'Reminder sent'}