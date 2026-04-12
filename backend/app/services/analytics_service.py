"""
Analytics Service - Data analysis and insights
"""
from datetime import datetime, timedelta
from sqlalchemy import func, desc
from collections import defaultdict

from app.extensions import db
from app.models.user import User
from app.models.mood import Mood
from app.models.daily_checkin import DailyCheckin
from app.models.crisis_alert import CrisisAlert
from app.models.donation import Donation
from app.models.booking import Booking
from app.utils.logger import get_logger
from app.constants.payment_status import PaymentStatus
from app.constants.booking_status import BookingStatus

logger = get_logger(__name__)

class AnalyticsService:
    """Service for analytics and insights"""

    def get_user_insights(self, user_id: int, days: int = 30) -> dict:
        """Get personalized insights for user"""
        start_date = datetime.utcnow() - timedelta(days=days)

        # Get mood data
        moods = Mood.query.filter(
            Mood.user_id == user_id,
            Mood.mood_date >= start_date.date()
        ).order_by(Mood.mood_date).all()

        # Get check-in data
        checkins = DailyCheckin.query.filter(
            DailyCheckin.user_id == user_id,
            DailyCheckin.checkin_date >= start_date.date()
        ).order_by(DailyCheckin.checkin_date).all()

        # Calculate trends
        mood_trend = self._calculate_trend([m.overall_mood for m in moods if m.overall_mood])
        anxiety_trend = self._calculate_trend([m.anxiety_level for m in moods if m.anxiety_level])
        stress_trend = self._calculate_trend([m.stress_level for m in moods if m.stress_level])

        # Find patterns
        patterns = self._find_patterns(moods, checkins)

        # Generate insights
        insights = []

        if mood_trend > 0.5:
            insights.append("Your mood has been improving over the past week. Great progress!")
        elif mood_trend < -0.5:
            insights.append("Your mood has been declining recently. It might help to talk about what's going on.")

        if anxiety_trend > 0.3:
            insights.append("Your anxiety levels have increased. Consider trying the breathing exercises in the therapeutic toolbox.")

        if len(checkins) >= 7 and all(c.checkin_date == c.checkin_date for c in checkins[-7:]):
            insights.append("Great consistency! You've completed daily check-ins for the past week.")

        # Best day analysis
        best_day = self._find_best_day(moods)
        if best_day:
            insights.append(f"You tend to have your best mood on {best_day}. What makes these days special?")

        return {
            'mood_trend': mood_trend,
            'anxiety_trend': anxiety_trend,
            'stress_trend': stress_trend,
            'patterns': patterns,
            'insights': insights,
            'mood_data': [{'date': m.mood_date.isoformat(), 'score': m.overall_mood} for m in moods if m.overall_mood],
            'checkin_data': [{'date': c.checkin_date.isoformat(), 'wellness': c.calculate_wellness_score()} for c in checkins]
        }

    def _calculate_trend(self, values: list) -> float:
        """Calculate trend from list of values"""
        if len(values) < 2:
            return 0

        # Simple linear regression slope
        n = len(values)
        x = list(range(n))
        x_mean = sum(x) / n
        y_mean = sum(values) / n

        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))

        if denominator == 0:
            return 0

        slope = numerator / denominator
        return slope

    def _find_patterns(self, moods: list, checkins: list) -> dict:
        """Find patterns in mood and check-in data"""
        patterns = {
            'best_day': None,
            'worst_day': None,
            'best_hour': None,
            'weekday_pattern': defaultdict(list),
            'correlations': {}
        }

        # Day of week patterns
        for mood in moods:
            if mood.overall_mood:
                day = mood.mood_date.strftime('%A')
                patterns['weekday_pattern'][day].append(mood.overall_mood)

        # Find best/worst days
        day_averages = {}
        for day, scores in patterns['weekday_pattern'].items():
            if scores:
                day_averages[day] = sum(scores) / len(scores)

        if day_averages:
            patterns['best_day'] = max(day_averages, key=day_averages.get)
            patterns['worst_day'] = min(day_averages, key=day_averages.get)

        # Sleep vs mood correlation
        sleep_mood = [(c.sleep_quality, c.mood_rating) for c in checkins if c.sleep_quality and c.mood_rating]
        if len(sleep_mood) > 3:
            patterns['correlations']['sleep_quality'] = self._calculate_correlation(
                [s[0] for s in sleep_mood], [s[1] for s in sleep_mood]
            )

        return patterns

    def _calculate_correlation(self, x: list, y: list) -> float:
        """Calculate Pearson correlation coefficient"""
        if len(x) != len(y) or len(x) < 2:
            return 0

        n = len(x)
        x_mean = sum(x) / n
        y_mean = sum(y) / n

        numerator = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
        denominator_x = sum((x[i] - x_mean) ** 2 for i in range(n))
        denominator_y = sum((y[i] - y_mean) ** 2 for i in range(n))

        if denominator_x == 0 or denominator_y == 0:
            return 0

        return numerator / ((denominator_x * denominator_y) ** 0.5)

    def _find_best_day(self, moods: list) -> str:
        """Find the day with best average mood"""
        day_scores = defaultdict(list)

        for mood in moods:
            if mood.overall_mood:
                day = mood.mood_date.strftime('%A')
                day_scores[day].append(mood.overall_mood)

        day_averages = {}
        for day, scores in day_scores.items():
            day_averages[day] = sum(scores) / len(scores)

        if day_averages:
            return max(day_averages, key=day_averages.get)
        return None

    def get_platform_metrics(self, days: int = 30) -> dict:
        """Get platform-wide metrics"""
        start_date = datetime.utcnow() - timedelta(days=days)

        # Active users
        active_users = User.query.filter(
            User.last_login >= start_date,
            User.is_active == True
        ).count()

        # New users
        new_users = User.query.filter(
            User.created_at >= start_date
        ).count()

        # Mood entries
        mood_entries = Mood.query.filter(
            Mood.created_at >= start_date
        ).count()

        # Check-ins
        checkins = DailyCheckin.query.filter(
            DailyCheckin.created_at >= start_date
        ).count()

        # Donations
        donations = Donation.query.filter(
            Donation.completed_at >= start_date,
            Donation.payment_status == PaymentStatus.COMPLETED
        ).count()
        donation_amount = db.session.query(func.sum(Donation.amount)).filter(
            Donation.completed_at >= start_date,
            Donation.payment_status == PaymentStatus.COMPLETED
        ).scalar() or 0

        # Crisis alerts
        crises = CrisisAlert.query.filter(
            CrisisAlert.detected_at >= start_date
        ).count()
        escalated = CrisisAlert.query.filter(
            CrisisAlert.detected_at >= start_date,
            CrisisAlert.escalated == True
        ).count()

        # Sessions
        sessions = Booking.query.filter(
            Booking.created_at >= start_date,
            Booking.status == BookingStatus.COMPLETED
        ).count()

        return {
            'period_days': days,
            'active_users': active_users,
            'new_users': new_users,
            'mood_entries': mood_entries,
            'daily_checkins': checkins,
            'donations': {
                'count': donations,
                'amount': float(donation_amount)
            },
            'crisis': {
                'total': crises,
                'escalated': escalated,
                'escalation_rate': (escalated / crises * 100) if crises > 0 else 0
            },
            'sessions_completed': sessions
        }

    def predict_crisis_risk(self, user_id: int) -> dict:
        """Predict crisis risk based on user data"""
        # Get recent data
        recent_moods = Mood.query.filter(
            Mood.user_id == user_id,
            Mood.created_at >= (datetime.utcnow() - timedelta(days=14))
        ).all()

        recent_checkins = DailyCheckin.query.filter(
            DailyCheckin.user_id == user_id,
            DailyCheckin.created_at >= (datetime.utcnow() - timedelta(days=14))
        ).all()

        # Calculate risk factors
        risk_factors = {}

        # Mood decline
        if len(recent_moods) >= 5:
            mood_values = [m.overall_mood for m in recent_moods[-5:] if m.overall_mood]
            if mood_values:
                trend = self._calculate_trend(mood_values)
                risk_factors['mood_decline'] = max(0, min(1, -trend / 10))

        # Check-in patterns
        if recent_checkins:
            missed_checkins = 0
            for i in range(7):
                date = (datetime.utcnow() - timedelta(days=i)).date()
                if not any(c.checkin_date == date for c in recent_checkins):
                    missed_checkins += 1
            risk_factors['missed_checkins'] = missed_checkins / 7

        # Anxiety/stress levels
        high_anxiety = sum(1 for c in recent_checkins if c.anxiety_level and c.anxiety_level > 7)
        if recent_checkins:
            risk_factors['high_anxiety'] = high_anxiety / len(recent_checkins)

        # Calculate overall risk
        overall_risk = sum(risk_factors.values()) / len(risk_factors) if risk_factors else 0

        return {
            'risk_score': overall_risk,
            'risk_level': self._get_risk_level(overall_risk),
            'risk_factors': risk_factors,
            'recommendations': self._generate_risk_recommendations(risk_factors, overall_risk)
        }

    def _get_risk_level(self, score: float) -> str:
        """Get risk level from score"""
        if score >= 0.7:
            return 'high'
        elif score >= 0.4:
            return 'medium'
        elif score >= 0.2:
            return 'low'
        else:
            return 'minimal'

    def _generate_risk_recommendations(self, risk_factors: dict, overall_risk: float) -> list:
        """Generate recommendations based on risk factors"""
        recommendations = []

        if risk_factors.get('mood_decline', 0) > 0.3:
            recommendations.append("Your mood has been declining. Consider scheduling a check-in with a volunteer.")

        if risk_factors.get('missed_checkins', 0) > 0.5:
            recommendations.append("You've missed several daily check-ins. These help us track your wellbeing.")

        if risk_factors.get('high_anxiety', 0) > 0.5:
            recommendations.append("Your anxiety levels have been elevated. Try the breathing exercises in the therapeutic toolbox.")

        if overall_risk > 0.5:
            recommendations.append("Your risk assessment indicates you may benefit from additional support. Our volunteers are available to talk.")

        return recommendations