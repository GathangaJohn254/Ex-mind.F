"""
Mood Repository - Mood tracking database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import func, desc, and_
from app.repositories.base_repository import BaseRepository
from app.models.mood import Mood
from app.extensions import db

class MoodRepository(BaseRepository[Mood]):
    """Repository for Mood model"""

    def __init__(self):
        super().__init__(Mood)

    def get_user_moods(self, user_id: int, days: int = 30,
                       page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get mood entries for a user"""
        start_date = datetime.utcnow() - timedelta(days=days)
        query = Mood.query.filter(
            Mood.user_id == user_id,
            Mood.created_at >= start_date
        )
        paginated = query.order_by(desc(Mood.mood_date)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_mood_by_date(self, user_id: int, mood_date: datetime.date) -> Optional[Mood]:
        """Get mood entry for specific date"""
        return self.get_by(user_id=user_id, mood_date=mood_date)

    def get_mood_trend(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """Get mood trend analysis"""
        start_date = datetime.utcnow() - timedelta(days=days)
        moods = Mood.query.filter(
            Mood.user_id == user_id,
            Mood.created_at >= start_date,
            Mood.overall_mood.isnot(None)
        ).order_by(Mood.mood_date).all()

        if not moods:
            return {'trend': 0, 'values': [], 'average': 0}

        values = [m.overall_mood for m in moods]
        avg = sum(values) / len(values)

        # Simple linear trend
        if len(values) > 1:
            x = list(range(len(values)))
            n = len(values)
            x_mean = sum(x) / n
            y_mean = sum(values) / n
            numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
            denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
            trend = numerator / denominator if denominator != 0 else 0
        else:
            trend = 0

        return {
            'trend': round(trend, 2),
            'values': values,
            'average': round(avg, 1),
            'best_mood': max(values),
            'worst_mood': min(values)
        }

    def get_mood_by_day_of_week(self, user_id: int, days: int = 90) -> Dict[str, float]:
        """Get average mood by day of week"""
        start_date = datetime.utcnow() - timedelta(days=days)
        moods = Mood.query.filter(
            Mood.user_id == user_id,
            Mood.created_at >= start_date,
            Mood.overall_mood.isnot(None)
        ).all()

        day_scores = {}
        for m in moods:
            day = m.mood_date.strftime('%A')
            if day not in day_scores:
                day_scores[day] = []
            day_scores[day].append(m.overall_mood)

        day_avg = {}
        for day, scores in day_scores.items():
            day_avg[day] = sum(scores) / len(scores)

        return day_avg

    def get_mood_stats(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """Get mood statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        moods = Mood.query.filter(
            Mood.user_id == user_id,
            Mood.created_at >= start_date
        ).all()

        total = len(moods)
        if total == 0:
            return {'total': 0, 'avg_mood': 0, 'avg_anxiety': 0, 'avg_stress': 0}

        avg_mood = sum(m.overall_mood for m in moods if m.overall_mood) / len([m for m in moods if m.overall_mood]) if any(m.overall_mood for m in moods) else 0
        avg_anxiety = sum(m.anxiety_level for m in moods if m.anxiety_level) / len([m for m in moods if m.anxiety_level]) if any(m.anxiety_level for m in moods) else 0
        avg_stress = sum(m.stress_level for m in moods if m.stress_level) / len([m for m in moods if m.stress_level]) if any(m.stress_level for m in moods) else 0

        return {
            'total': total,
            'avg_mood': round(avg_mood, 1),
            'avg_anxiety': round(avg_anxiety, 1),
            'avg_stress': round(avg_stress, 1),
            'emotions': self._get_emotion_counts(moods)
        }

    def _get_emotion_counts(self, moods: List[Mood]) -> Dict[str, int]:
        """Count emotion occurrences"""
        counts = {}
        for m in moods:
            for emotion in m.emotions:
                counts[emotion] = counts.get(emotion, 0) + 1
        return counts