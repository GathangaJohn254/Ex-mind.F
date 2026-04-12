"""
Journal Repository - Journal database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import desc, and_
from app.repositories.base_repository import BaseRepository
from app.models.journal import Journal
from app.extensions import db

class JournalRepository(BaseRepository[Journal]):
    """Repository for Journal model"""

    def __init__(self):
        super().__init__(Journal)

    def get_user_entries(self, user_id: int, entry_type: str = None,
                         page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get journal entries for a user"""
        query = Journal.query.filter_by(user_id=user_id)
        if entry_type:
            query = query.filter_by(entry_type=entry_type)
        paginated = query.order_by(desc(Journal.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_entries_by_date_range(self, user_id: int, start_date: datetime,
                                  end_date: datetime) -> List[Journal]:
        """Get entries within date range"""
        return Journal.query.filter(
            Journal.user_id == user_id,
            Journal.created_at >= start_date,
            Journal.created_at <= end_date
        ).order_by(Journal.created_at).all()

    def get_shared_entries(self, user_id: int) -> List[Journal]:
        """Get entries shared with user"""
        return Journal.query.filter(
            Journal.shared_with.contains([user_id]),
            Journal.is_private == True
        ).order_by(desc(Journal.created_at)).all()

    def get_entries_with_sentiment(self, user_id: int, sentiment: str,
                                   days: int = 30) -> List[Journal]:
        """Get entries with specific sentiment"""
        start_date = datetime.utcnow() - timedelta(days=days)
        return Journal.query.filter(
            Journal.user_id == user_id,
            Journal.sentiment_label == sentiment,
            Journal.created_at >= start_date
        ).order_by(desc(Journal.created_at)).all()

    def get_journal_stats(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """Get journal statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        entries = Journal.query.filter(
            Journal.user_id == user_id,
            Journal.created_at >= start_date
        ).all()

        total = len(entries)
        if total == 0:
            return {'total': 0, 'avg_sentiment': 0, 'by_type': {}, 'by_sentiment': {}}

        avg_sentiment = sum(e.sentiment_score for e in entries if e.sentiment_score) / total

        by_type = {}
        by_sentiment = {}
        for e in entries:
            by_type[e.entry_type] = by_type.get(e.entry_type, 0) + 1
            if e.sentiment_label:
                by_sentiment[e.sentiment_label] = by_sentiment.get(e.sentiment_label, 0) + 1

        return {
            'total': total,
            'avg_sentiment': round(avg_sentiment, 2),
            'by_type': by_type,
            'by_sentiment': by_sentiment
        }