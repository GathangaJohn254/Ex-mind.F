"""
Conversation Engine - Core conversation processing
"""
import asyncio
from typing import Dict, Any, Optional
from app.ai.intent_classifier import IntentClassifier
from app.ai.sentiment_analyzer import SentimentAnalyzer
from app.ai.crisis_detector import CrisisDetector
from app.ai.response_generator import ResponseGenerator
from app.ai.context_manager import ContextManager
from app.ai.emotion_recognition import EmotionRecognizer
from app.utils.logger import get_logger

logger = get_logger(__name__)

class ConversationEngine:
    """Main conversation engine orchestrating AI components"""

    def __init__(self):
        self.intent_classifier = IntentClassifier()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.crisis_detector = CrisisDetector()
        self.response_generator = ResponseGenerator()
        self.context_manager = ContextManager()
        self.emotion_recognizer = EmotionRecognizer()

    async def process_message(self, user_id: int, message: str,
                              language: str = 'en') -> Dict[str, Any]:
        """Process user message and generate response"""
        try:
            # Get user context
            context = self.context_manager.get_context(user_id)

            # Analyze sentiment
            sentiment = self.sentiment_analyzer.analyze(message, language)

            # Detect intent
            intent = self.intent_classifier.classify(message, language)

            # Check for crisis
            crisis_result = self.crisis_detector.detect(message, sentiment)

            # Recognize emotion
            emotion = self.emotion_recognizer.recognize(message, sentiment)

            # Generate response
            response = self.response_generator.generate(
                message=message,
                intent=intent,
                sentiment=sentiment,
                emotion=emotion,
                crisis=crisis_result,
                context=context,
                language=language
            )

            # Update context
            self.context_manager.update_context(
                user_id, message, response['text'],
                sentiment, intent['intent']
            )

            # Handle crisis escalation
            if crisis_result['is_crisis']:
                self.context_manager.set_crisis_flag(user_id)

            return {
                'success': True,
                'response': response['text'],
                'sentiment': sentiment,
                'intent': intent,
                'emotion': emotion,
                'crisis_detected': crisis_result['is_crisis'],
                'crisis_risk': crisis_result.get('risk_score', 0),
                'suggestions': response.get('suggestions', []),
                'conversation_id': context.get('session_id')
            }

        except Exception as e:
            logger.error(f"Conversation processing error: {str(e)}")
            return {
                'success': False,
                'error': 'PROCESSING_ERROR',
                'message': 'Failed to process message'
            }

    def get_conversation_summary(self, user_id: int) -> Dict[str, Any]:
        """Get summary of conversation history"""
        return self.context_manager.get_conversation_summary(user_id)

    def reset_conversation(self, user_id: int) -> bool:
        """Reset conversation context"""
        try:
            self.context_manager.reset_context(user_id)
            return True
        except Exception as e:
            logger.error(f"Reset conversation error: {str(e)}")
            return False