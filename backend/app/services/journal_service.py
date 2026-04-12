"""
Journal Service - Journal entry management
"""
from datetime import datetime
from sqlalchemy import desc

from app.extensions import db
from app.models.journal import Journal
from app.models.mood import Mood
from app.services.sentiment_service import SentimentService
from app.services.circle_support_service import CircleSupportService
from app.utils.logger import get_logger

logger = get_logger(__name__)

class JournalService:
    """Service for journal operations"""

    def __init__(self):
        self.sentiment_service = SentimentService()
        self.circle_service = CircleSupportService()

    def create_entry(self, user_id: int, data: dict) -> dict:
        """Create a journal entry"""
        try:
            entry = Journal(
                user_id=user_id,
                title=data.get('title'),
                content=data['content'],
                entry_type=data.get('entry_type', 'personal'),
                tags=data.get('tags', []),
                is_private=data.get('is_private', True),
                attachments=data.get('attachments', [])
            )

            # Link to mood if provided
            if data.get('mood_id'):
                entry.mood_id = data.get('mood_id')
            elif data.get('mood_date'):
                mood = Mood.query.filter_by(
                    user_id=user_id,
                    mood_date=data['mood_date']
                ).first()
                if mood:
                    entry.mood_id = mood.mood_id

            db.session.add(entry)
            db.session.commit()

            # Analyze sentiment asynchronously
            self._analyze_sentiment(entry.journal_id)

            logger.info(f"Journal entry created: {entry.journal_id} for user {user_id}")

            return {
                'success': True,
                'entry': entry.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Journal creation error: {str(e)}")
            return {'success': False, 'error': 'CREATE_FAILED', 'message': 'Failed to create journal entry'}

    def _analyze_sentiment(self, journal_id: int) -> None:
        """Analyze sentiment of journal entry (async)"""
        try:
            entry = Journal.query.get(journal_id)
            if entry:
                result = self.sentiment_service.analyze(entry.content)
                entry.sentiment_score = result['score']
                entry.sentiment_label = result['label']
                entry.keywords = result.get('keywords', [])
                db.session.commit()
        except Exception as e:
            logger.error(f"Sentiment analysis error: {str(e)}")

    def get_entries(self, user_id: int, entry_type: str = None,
                    page: int = 1, per_page: int = 20) -> dict:
        """Get user's journal entries"""
        query = Journal.query.filter_by(user_id=user_id)

        if entry_type:
            query = query.filter_by(entry_type=entry_type)

        paginated = query.order_by(desc(Journal.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'success': True,
            'entries': [e.to_dict() for e in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_entry(self, journal_id: int, user_id: int) -> dict:
        """Get specific journal entry"""
        entry = Journal.query.filter_by(
            journal_id=journal_id,
            user_id=user_id
        ).first()

        if not entry:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Journal entry not found'}

        return {
            'success': True,
            'entry': entry.to_dict()
        }

    def update_entry(self, journal_id: int, user_id: int, data: dict) -> dict:
        """Update journal entry"""
        try:
            entry = Journal.query.filter_by(
                journal_id=journal_id,
                user_id=user_id
            ).first()

            if not entry:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Journal entry not found'}

            for key, value in data.items():
                if hasattr(entry, key) and key not in ['journal_id', 'user_id', 'created_at']:
                    setattr(entry, key, value)

            db.session.commit()

            # Re-analyze sentiment if content changed
            if 'content' in data:
                self._analyze_sentiment(journal_id)

            return {
                'success': True,
                'entry': entry.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Journal update error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to update entry'}

    def delete_entry(self, journal_id: int, user_id: int) -> dict:
        """Delete journal entry"""
        try:
            entry = Journal.query.filter_by(
                journal_id=journal_id,
                user_id=user_id
            ).first()

            if not entry:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Journal entry not found'}

            db.session.delete(entry)
            db.session.commit()

            return {'success': True, 'message': 'Entry deleted'}

        except Exception as e:
            db.session.rollback()
            logger.error(f"Journal deletion error: {str(e)}")
            return {'success': False, 'error': 'DELETE_FAILED', 'message': 'Failed to delete entry'}

    def share_entry(self, journal_id: int, user_id: int, share_with: list) -> dict:
        """Share journal entry with circle members"""
        try:
            entry = Journal.query.filter_by(
                journal_id=journal_id,
                user_id=user_id
            ).first()

            if not entry:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Journal entry not found'}

            # Share with circle
            result = self.circle_service.share_with_circle(
                user_id, 'journal', journal_id, share_with
            )

            if result['success']:
                entry.shared_with = result['shared_with']
                db.session.commit()

            return result

        except Exception as e:
            logger.error(f"Share entry error: {str(e)}")
            return {'success': False, 'error': 'SHARE_FAILED', 'message': 'Failed to share entry'}