"""
Context Manager - Maintain conversation context and memory
"""
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import deque
from app.utils.logger import get_logger

logger = get_logger(__name__)

class ContextManager:
    """Manage conversation context and user memory"""

    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self.user_contexts = {}  # user_id -> context

    def get_context(self, user_id: int) -> Dict[str, Any]:
        """Get user's conversation context"""
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = {
                'history': deque(maxlen=self.max_history),
                'topics': [],
                'sentiment_history': [],
                'last_interaction': None,
                'user_info': {},
                'session_id': None,
                'crisis_flag': False
            }
        return self.user_contexts[user_id]

    def update_context(self, user_id: int, message: str, response: str,
                       sentiment: Dict, intent: str) -> None:
        """Update user context with new interaction"""
        context = self.get_context(user_id)

        # Add to history
        context['history'].append({
            'timestamp': datetime.utcnow().isoformat(),
            'user_message': message,
            'ai_response': response,
            'sentiment': sentiment,
            'intent': intent
        })

        # Update sentiment history
        if sentiment:
            context['sentiment_history'].append({
                'timestamp': datetime.utcnow().isoformat(),
                'score': sentiment.get('score', 0),
                'label': sentiment.get('label', 'neutral')
            })

        # Update topics
        if intent and intent not in context['topics']:
            context['topics'].append(intent)

        context['last_interaction'] = datetime.utcnow()

    def update_user_info(self, user_id: int, info: Dict[str, Any]) -> None:
        """Update stored user information"""
        context = self.get_context(user_id)
        context['user_info'].update(info)

    def get_recent_sentiment(self, user_id: int, hours: int = 24) -> List[Dict]:
        """Get recent sentiment history"""
        context = self.get_context(user_id)
        cutoff = datetime.utcnow() - timedelta(hours=hours)

        return [
            s for s in context['sentiment_history']
            if datetime.fromisoformat(s['timestamp']) > cutoff
        ]

    def get_sentiment_trend(self, user_id: int) -> float:
        """Calculate sentiment trend over last 10 interactions"""
        context = self.get_context(user_id)
        recent = list(context['sentiment_history'])[-10:]

        if len(recent) < 2:
            return 0

        scores = [s['score'] for s in recent]
        # Simple linear trend
        n = len(scores)
        x = list(range(n))
        x_mean = sum(x) / n
        y_mean = sum(scores) / n
        numerator = sum((x[i] - x_mean) * (scores[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))

        if denominator == 0:
            return 0

        return numerator / denominator

    def get_top_topics(self, user_id: int, limit: int = 5) -> List[str]:
        """Get most discussed topics"""
        context = self.get_context(user_id)

        from collections import Counter
        topic_counts = Counter(context['topics'])
        return [topic for topic, _ in topic_counts.most_common(limit)]

    def get_recent_issues(self, user_id: int) -> List[str]:
        """Get recent issues/topics discussed"""
        context = self.get_context(user_id)
        recent = list(context['history'])[-20:]

        issues = []
        for interaction in recent:
            if interaction.get('intent') in ['anxiety', 'depression', 'stress', 'crisis']:
                issues.append({
                    'intent': interaction['intent'],
                    'timestamp': interaction['timestamp']
                })

        return issues

    def set_crisis_flag(self, user_id: int) -> None:
        """Set crisis flag for user"""
        context = self.get_context(user_id)
        context['crisis_flag'] = True

    def clear_crisis_flag(self, user_id: int) -> None:
        """Clear crisis flag for user"""
        context = self.get_context(user_id)
        context['crisis_flag'] = False

    def get_crisis_flag(self, user_id: int) -> bool:
        """Get crisis flag status"""
        context = self.get_context(user_id)
        return context.get('crisis_flag', False)

    def get_conversation_summary(self, user_id: int) -> Dict[str, Any]:
        """Generate summary of conversation history"""
        context = self.get_context(user_id)

        recent_sentiments = [s['label'] for s in context['sentiment_history'][-10:]]
        sentiment_summary = {}
        for s in recent_sentiments:
            sentiment_summary[s] = sentiment_summary.get(s, 0) + 1

        return {
            'total_interactions': len(context['history']),
            'top_topics': self.get_top_topics(user_id),
            'sentiment_summary': sentiment_summary,
            'sentiment_trend': self.get_sentiment_trend(user_id),
            'last_interaction': context['last_interaction'],
            'has_crisis_flag': context['crisis_flag'],
            'user_info': context['user_info']
        }

    def reset_context(self, user_id: int) -> None:
        """Reset user context"""
        if user_id in self.user_contexts:
            del self.user_contexts[user_id]
            logger.info(f"Reset context for user {user_id}")

    def prune_old_contexts(self, days: int = 7) -> int:
        """Remove contexts older than specified days"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        pruned = 0

        for user_id, context in list(self.user_contexts.items()):
            last = context.get('last_interaction')
            if last and last < cutoff:
                del self.user_contexts[user_id]
                pruned += 1

        logger.info(f"Pruned {pruned} old contexts")
        return pruned