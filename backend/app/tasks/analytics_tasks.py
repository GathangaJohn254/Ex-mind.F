"""
Analytics Tasks - Background analytics processing
"""
from datetime import datetime, timedelta
from app.tasks.celery_app import celery
from app.extensions import db
from app.models.user import User
from app.models.mood import Mood
from app.models.daily_checkin import DailyCheckin
from app.models.crisis_alert import CrisisAlert
from app.utils.logger import get_logger

logger = get_logger(__name__)

@celery.task(name='app.tasks.analytics_tasks.process_daily_analytics')
def process_daily_analytics():
    """Process daily analytics data"""
    from sqlalchemy import func
    
    yesterday = datetime.utcnow().date() - timedelta(days=1)
    
    # New users count
    new_users = User.query.filter(
        func.date(User.created_at) == yesterday
    ).count()
    
    # Active users (logged in yesterday)
    active_users = User.query.filter(
        func.date(User.last_login) == yesterday
    ).count()
    
    # Mood entries
    mood_entries = Mood.query.filter(
        func.date(Mood.created_at) == yesterday
    ).count()
    
    # Daily check-ins
    checkins = DailyCheckin.query.filter(
        func.date(DailyCheckin.created_at) == yesterday
    ).count()
    
    # Crisis alerts
    crises = CrisisAlert.query.filter(
        func.date(CrisisAlert.detected_at) == yesterday
    ).count()
    
    analytics = {
        'date': yesterday.isoformat(),
        'new_users': new_users,
        'active_users': active_users,
        'mood_entries': mood_entries,
        'daily_checkins': checkins,
        'crisis_alerts': crises
    }
    
    # Store analytics (could save to database)
    logger.info(f"Daily analytics processed: {analytics}")
    
    return analytics

@celery.task(name='app.tasks.analytics_tasks.update_user_insights')
def update_user_insights(user_id: int):
    """Update user insights and recommendations"""
    from app.services.analytics_service import AnalyticsService
    
    service = AnalyticsService()
    insights = service.get_user_insights(user_id)
    
    # Store insights in user metadata
    user = User.query.get(user_id)
    if user:
        if 'insights' not in user.metadata:
            user.metadata['insights'] = {}
        user.metadata['insights']['last_updated'] = datetime.utcnow().isoformat()
        user.metadata['insights']['data'] = insights
        db.session.commit()
    
    return {'user_id': user_id, 'insights_generated': True}

@celery.task(name='app.tasks.analytics_tasks.calculate_user_streaks')
def calculate_user_streaks():
    """Calculate and update user streaks"""
    from app.models.profile import Profile
    from datetime import date, timedelta
    
    profiles = Profile.query.all()
    
    for profile in profiles:
        if profile.last_checkin_date:
            # Check if streak is broken
            days_since_last = (date.today() - profile.last_checkin_date).days
            if days_since_last > 1:
                # Streak broken
                profile.current_streak = 0
            elif days_since_last == 1:
                # Streak continues
                profile.current_streak += 1
                if profile.current_streak > profile.longest_streak:
                    profile.longest_streak = profile.current_streak
    
    db.session.commit()
    
    return {'profiles_updated': len(profiles)}

@celery.task(name='app.tasks.analytics_tasks.detect_at_risk_users')
def detect_at_risk_users():
    """Detect users who may be at risk based on recent data"""
    from app.models.mood import Mood
    from app.models.daily_checkin import DailyCheckin
    from app.models.crisis_detection_service import CrisisDetectionService
    from app.services.crisis_detection_service import CrisisDetectionService
    
    service = CrisisDetectionService()
    at_risk_users = []
    
    # Get users with declining mood
    recent_moods = Mood.query.filter(
        Mood.created_at >= (datetime.utcnow() - timedelta(days=14))
    ).all()
    
    # Group by user
    user_moods = {}
    for mood in recent_moods:
        if mood.user_id not in user_moods:
            user_moods[mood.user_id] = []
        user_moods[mood.user_id].append(mood.overall_mood)
    
    # Check for declining trends
    for user_id, moods in user_moods.items():
        if len(moods) >= 5:
            # Simple trend detection
            trend = (moods[-1] - moods[0]) / len(moods)
            if trend < -0.5:  # Significant decline
                at_risk_users.append(user_id)
    
    # Create alerts for at-risk users
    for user_id in at_risk_users:
        service.create_alert(
            user_id=user_id,
            source='analytics',
            risk_score=0.5,
            context={'reason': 'declining_mood', 'trend': trend}
        )
    
    return {'at_risk_users': len(at_risk_users)}

@celery.task(name='app.tasks.analytics_tasks.generate_weekly_summary')
def generate_weekly_summary(user_id: int):
    """Generate weekly summary for user"""
    from app.services.email_service import EmailService
    from app.models.user import User
    from app.services.daily_checkin_service import DailyCheckinService
    
    user = User.query.get(user_id)
    if not user or not user.email:
        return {'error': 'User not found or no email'}
    
    checkin_service = DailyCheckinService()
    summary = checkin_service.get_weekly_summary(user_id)
    
    # Send email summary
    email_service = EmailService()
    email_service.send_email(
        to=user.email,
        subject="Your Weekly Wellness Summary",
        template="weekly_summary",
        name=user.first_name,
        summary=summary
    )
    
    return {'user_id': user_id, 'summary_sent': True}