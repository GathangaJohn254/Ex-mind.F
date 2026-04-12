"""
Crisis Repository - Crisis alert database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import func, desc, and_
from app.repositories.base_repository import BaseRepository
from app.models.crisis_alert import CrisisAlert
from app.constants.crisis_levels import CrisisLevel
from app.extensions import db

class CrisisRepository(BaseRepository[CrisisAlert]):
    """Repository for CrisisAlert model"""

    def __init__(self):
        super().__init__(CrisisAlert)

    def get_user_alerts(self, user_id: int, resolved: bool = None,
                        page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get crisis alerts for a user"""
        query = CrisisAlert.query.filter_by(user_id=user_id)
        if resolved is not None:
            query = query.filter_by(resolved=resolved)
        paginated = query.order_by(desc(CrisisAlert.detected_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_volunteer_alerts(self, volunteer_id: int, resolved: bool = None,
                             page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get alerts assigned to a volunteer"""
        query = CrisisAlert.query.filter_by(volunteer_id=volunteer_id)
        if resolved is not None:
            query = query.filter_by(resolved=resolved)
        paginated = query.order_by(desc(CrisisAlert.detected_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_pending_alerts(self) -> List[CrisisAlert]:
        """Get unresolved alerts that need attention"""
        return CrisisAlert.query.filter(
            CrisisAlert.resolved == False,
            CrisisAlert.escalated == True
        ).order_by(desc(CrisisAlert.risk_score)).all()

    def get_crisis_stats(self, days: int = 30) -> Dict[str, Any]:
        """Get crisis statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        alerts = CrisisAlert.query.filter(
            CrisisAlert.detected_at >= start_date
        ).all()

        total = len(alerts)
        escalated = sum(1 for a in alerts if a.escalated)
        resolved = sum(1 for a in alerts if a.resolved)

        by_risk = {}
        for alert in alerts:
            level = alert.risk_level
            by_risk[level] = by_risk.get(level, 0) + 1

        response_times = [a.volunteer_response_time for a in alerts if a.volunteer_response_time]
        avg_response = sum(response_times) / len(response_times) if response_times else 0

        return {
            'total': total,
            'escalated': escalated,
            'escalation_rate': (escalated / total * 100) if total > 0 else 0,
            'resolved': resolved,
            'resolution_rate': (resolved / total * 100) if total > 0 else 0,
            'by_risk_level': by_risk,
            'avg_response_time': round(avg_response, 1)
        }

    def get_user_risk_trend(self, user_id: int, days: int = 30) -> List[Dict[str, Any]]:
        """Get user's risk score trend"""
        start_date = datetime.utcnow() - timedelta(days=days)
        alerts = CrisisAlert.query.filter(
            CrisisAlert.user_id == user_id,
            CrisisAlert.detected_at >= start_date
        ).order_by(CrisisAlert.detected_at).all()

        return [
            {
                'date': a.detected_at.isoformat(),
                'risk_score': a.risk_score,
                'risk_level': a.risk_level,
                'escalated': a.escalated,
                'resolved': a.resolved
            }
            for a in alerts
        ]