"""
AI Service - Core AI functionality
"""
import json
from typing import Dict, Any, List
from datetime import datetime

from app.extensions import db
from app.models.conversation import Conversation
from app.models.user import User
from app.utils.logger import get_logger
from app.services.sentiment_service import SentimentService
from app.services.crisis_detection_service import CrisisDetectionService

logger = get_logger(__name__)

class AIService:
    """Core AI service for conversational support"""

    def __init__(self):
        self.sentiment_service = SentimentService()
        self.crisis_detection = CrisisDetectionService()

    def process_message(self, user_id: int, message: str, session_id: str = None) -> Dict[str, Any]:
        """Process user message and generate AI response"""
        try:
            # Get or create conversation
            conversation = self._get_or_create_conversation(user_id, session_id)

            # Add user message
            conversation.add_message('user', message)

            # Analyze sentiment
            sentiment_result = self.sentiment_service.analyze(message)

            # Check for crisis
            crisis_result = self.crisis_detection.detect(message, sentiment_result)

            # Generate response based on sentiment and crisis
            if crisis_result['is_crisis']:
                response = self._handle_crisis_response(message, crisis_result)
                conversation.crisis_flags.append({
                    'timestamp': datetime.utcnow().isoformat(),
                    'message': message,
                    'risk_score': crisis_result['risk_score'],
                    'risk_level': crisis_result['risk_level']
                })
                conversation.escalated = True
            else:
                response = self._generate_response(message, sentiment_result, conversation)

            # Add AI response
            conversation.add_message('ai', response)

            # Update conversation metadata
            conversation.sentiment_scores.append(sentiment_result)
            conversation.average_sentiment = self._calculate_average_sentiment(conversation.sentiment_scores)

            db.session.commit()

            return {
                'success': True,
                'response': response,
                'sentiment': sentiment_result,
                'crisis_detected': crisis_result['is_crisis'],
                'conversation_id': conversation.conv_id,
                'session_id': conversation.session_id
            }

        except Exception as e:
            logger.error(f"AI processing error: {str(e)}")
            return {
                'success': False,
                'error': 'AI_PROCESSING_ERROR',
                'message': 'Failed to process message'
            }

    def _get_or_create_conversation(self, user_id: int, session_id: str = None) -> Conversation:
        """Get existing or create new conversation"""
        if session_id:
            conversation = Conversation.query.filter_by(
                session_id=session_id,
                user_id=user_id
            ).first()

            if conversation and conversation.status == 'active':
                return conversation

        # Create new conversation
        import uuid
        new_session_id = str(uuid.uuid4())

        conversation = Conversation(
            user_id=user_id,
            session_id=new_session_id,
            conversation_type='ai',
            status='active',
            messages=[],
            sentiment_scores=[],
            crisis_flags=[]
        )

        # Add welcome message
        welcome_msg = self._get_welcome_message()
        conversation.add_message('ai', welcome_msg)

        db.session.add(conversation)
        db.session.commit()

        return conversation

    def _generate_response(self, message: str, sentiment: Dict, conversation: Conversation) -> str:
        """Generate AI response based on message and context"""
        # Simple rule-based response generation (would use LLM in production)
        sentiment_label = sentiment.get('label', 'neutral')
        score = sentiment.get('score', 0)

        # Get user context
        user = User.query.get(conversation.user_id)

        # Personalized greeting based on time of day
        hour = datetime.utcnow().hour
        if hour < 12:
            time_greeting = "Good morning"
        elif hour < 17:
            time_greeting = "Good afternoon"
        else:
            time_greeting = "Good evening"

        # Personalize if name available
        if user and user.first_name:
            greeting = f"{time_greeting}, {user.first_name}"
        else:
            greeting = time_greeting

        # Sentiment-based responses
        if sentiment_label == 'positive' and score > 0.6:
            return f"{greeting}! I'm glad to hear you're feeling positive. Would you like to share what's going well? Or we can explore ways to build on this positive energy."

        elif sentiment_label == 'negative' and score < -0.3:
            return f"{greeting}. I hear that you're going through a difficult time. I'm here to listen and support you. Would you like to talk about what's bothering you, or try a calming exercise together?"

        elif 'anxiety' in message.lower() or 'anxious' in message.lower():
            return f"{greeting}. I notice you mentioned feeling anxious. That's a common experience. Would you like to try a quick breathing exercise? It can help calm your nervous system in moments of anxiety."

        elif 'stress' in message.lower() or 'stressed' in message.lower():
            return f"{greeting}. I hear that you're feeling stressed. Stress is your body's way of responding to demands. Let's explore some ways to manage it. Would you like to try a stress-relief technique or talk through what's causing the stress?"

        elif 'sad' in message.lower() or 'depressed' in message.lower():
            return f"{greeting}. I'm sorry you're feeling sad. It's okay to feel this way. I'm here with you. Would you like to share what's on your mind, or try a mood-lifting exercise?"

        elif 'happy' in message.lower() or 'good' in message.lower():
            return f"{greeting}! That's wonderful to hear. What's contributed to this positive feeling? Celebrating these moments can help us cultivate more of them."

        elif 'thank' in message.lower():
            return f"You're very welcome! I'm glad I could help. Remember, I'm always here when you need someone to talk to. Is there anything else you'd like to explore?"

        else:
            # General response
            responses = [
                f"{greeting}. How are you feeling today?",
                f"{greeting}. I'm here to listen. What would you like to talk about?",
                f"{greeting}. Thank you for sharing. Would you like to explore that further?",
                f"{greeting}. That's helpful to know. How does that affect your day-to-day life?",
                f"{greeting}. I appreciate you sharing that with me. What support would be most helpful right now?"
            ]

            import random
            return random.choice(responses)

    def _handle_crisis_response(self, message: str, crisis_result: Dict) -> str:
        """Generate crisis response"""
        risk_level = crisis_result.get('risk_level', 'medium')

        if risk_level == 'critical':
            return ("I'm very concerned about what you're sharing. Your safety is the most important thing right now. "
                    "I want to connect you with a trained crisis volunteer who can provide immediate support. "
                    "Would that be okay? You can also call the Befrienders Kenya helpline at 0722 178 177.")
        elif risk_level == 'high':
            return ("I'm hearing that you're going through an extremely difficult time. "
                    "I think it would be helpful to connect you with one of our trained volunteers who can provide additional support. "
                    "Would you like me to arrange that for you?")
        else:
            return ("Thank you for sharing this with me. What you're going through sounds challenging. "
                    "I want to make sure you get the support you need. Would you like to talk to a trained volunteer "
                    "who can help work through these feelings with you?")

    def _calculate_average_sentiment(self, sentiments: List[Dict]) -> float:
        """Calculate average sentiment score from list"""
        if not sentiments:
            return 0

        scores = [s.get('score', 0) for s in sentiments]
        return sum(scores) / len(scores)

    def _get_welcome_message(self) -> str:
        """Get personalized welcome message"""
        hour = datetime.utcnow().hour

        if hour < 12:
            time_msg = "Good morning"
        elif hour < 17:
            time_msg = "Good afternoon"
        else:
            time_msg = "Good evening"

        return (f"{time_msg}! I'm Ex-Mind, your AI wellness companion. "
                "I'm here to listen, support you, and help you navigate your mental health journey. "
                "You can talk to me about anything - your feelings, challenges, or just share what's on your mind. "
                "How are you feeling today?")