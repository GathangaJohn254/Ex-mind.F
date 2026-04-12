"""
Conversation Repository - Conversation database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import desc, and_
from app.repositories.base_repository import BaseRepository
from app.models.conversation import Conversation
from app.extensions import db

class ConversationRepository(BaseRepository[Conversation]):
    """Repository for Conversation model"""

    def __init__(self):
        super().__init__(Conversation)

    def get_by_session_id(self, session_id: str) -> Optional[Conversation]:
        """Get conversation by session ID"""
        return self.get_by(session_id=session_id)

    def get_user_conversations(self, user_id: int, page: int = 1,
                               per_page: int = 20) -> Dict[str, Any]:
        """Get user's conversations"""
        return self.get_paginated(
            page=page, per_page=per_page, order_by=desc(Conversation.created_at),
            user_id=user_id
        )

    def get_active_conversation(self, user_id: int, conv_type: str = 'ai') -> Optional[Conversation]:
        """Get active conversation for user"""
        return self.get_by(user_id=user_id, conversation_type=conv_type, status='active')

    def get_crisis_conversations(self, user_id: int, limit: int = 10) -> List[Conversation]:
        """Get conversations that had crisis flags"""
        return Conversation.query.filter(
            Conversation.user_id == user_id,
            Conversation.crisis_flags.isnot(None),
            Conversation.crisis_flags != []
        ).order_by(desc(Conversation.created_at)).limit(limit).all()

    def get_volunteer_conversations(self, volunteer_id: int, page: int = 1,
                                    per_page: int = 20) -> Dict[str, Any]:
        """Get conversations handled by a volunteer"""
        return self.get_paginated(
            page=page, per_page=per_page,
            order_by=desc(Conversation.created_at),
            volunteer_id=volunteer_id
        )

    def get_old_conversations(self, days: int = 30) -> List[Conversation]:
        """Get old conversations for cleanup"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        return Conversation.query.filter(
            Conversation.ended_at < cutoff,
            Conversation.status == 'closed'
        ).all()

    def get_conversation_stats(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """Get conversation statistics for a user"""
        start_date = datetime.utcnow() - timedelta(days=days)
        conversations = Conversation.query.filter(
            Conversation.user_id == user_id,
            Conversation.created_at >= start_date
        ).all()

        total = len(conversations)
        crisis_count = sum(1 for c in conversations if c.crisis_flags)
        escalated = sum(1 for c in conversations if c.escalated)

        return {
            'total_conversations': total,
            'crisis_detected': crisis_count,
            'escalated': escalated,
            'average_sentiment': sum(c.average_sentiment for c in conversations if c.average_sentiment) / total if total > 0 else 0
        }