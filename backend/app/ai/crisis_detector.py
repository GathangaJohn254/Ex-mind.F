"""
Crisis Detector - Detect crisis situations from text
"""
import re
import joblib
import numpy as np
from typing import Dict, Any, List
from app.utils.logger import get_logger

logger = get_logger(__name__)

class CrisisDetector:
    """Detect crisis situations from user messages"""

    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.load_model()

        # Crisis keywords with weights
        self.crisis_keywords = {
            # Critical (weight 1.0)
            'suicide': 1.0, 'kill myself': 1.0, 'end my life': 1.0,
            'want to die': 1.0, 'no reason to live': 1.0, 'better off dead': 1.0,

            # High (weight 0.8)
            'hurt myself': 0.8, 'self harm': 0.8, 'can\'t go on': 0.8,
            'give up': 0.8, 'hopeless': 0.8, 'worthless': 0.8,

            # Medium (weight 0.6)
            'no one cares': 0.6, 'want to sleep forever': 0.6,
            'nothing matters': 0.6, 'trapped': 0.6,

            # Low (weight 0.4)
            'depressed': 0.4, 'anxious': 0.4, 'overwhelmed': 0.4,
            'can\'t handle': 0.4, 'stressed out': 0.4
        }

        # Risk thresholds
        self.thresholds = {
            'low': 0.3,
            'medium': 0.5,
            'high': 0.7,
            'critical': 0.85
        }

    def load_model(self):
        """Load trained model if available"""
        try:
            self.model = joblib.load('app/ai/models/crisis_model/model.pkl')
            self.vectorizer = joblib.load('app/ai/models/crisis_model/vectorizer.pkl')
            logger.info("Crisis detection model loaded")
        except Exception as e:
            logger.warning(f"Could not load crisis model: {str(e)}")
            self.model = None

    def detect(self, text: str, sentiment: Dict = None) -> Dict[str, Any]:
        """Detect crisis from text"""
        text_lower = text.lower()

        # 1. Keyword matching
        keyword_score = self._keyword_matching(text_lower)

        # 2. Sentiment-based score
        sentiment_score = 0
        if sentiment:
            sentiment_score = self._sentiment_based_score(sentiment)

        # 3. ML model score (if available)
        ml_score = self._ml_score(text) if self.model else 0

        # Combine scores (weighted)
        combined_score = (keyword_score * 0.5) + (sentiment_score * 0.3) + (ml_score * 0.2)

        # Determine risk level
        risk_level = self._get_risk_level(combined_score)

        return {
            'is_crisis': combined_score >= self.thresholds['medium'],
            'risk_score': round(combined_score, 3),
            'risk_level': risk_level,
            'keyword_score': round(keyword_score, 3),
            'sentiment_score': round(sentiment_score, 3),
            'ml_score': round(ml_score, 3),
            'matched_keywords': self._get_matched_keywords(text_lower)
        }

    def _keyword_matching(self, text: str) -> float:
        """Calculate score based on crisis keywords"""
        max_score = 0
        matched = []

        for keyword, weight in self.crisis_keywords.items():
            if keyword in text:
                max_score = max(max_score, weight)
                matched.append(keyword)

        return max_score

    def _sentiment_based_score(self, sentiment: Dict) -> float:
        """Calculate crisis score from sentiment"""
        score = sentiment.get('score', 0)
        label = sentiment.get('label', 'neutral')

        # Negative sentiment increases crisis risk
        if label == 'negative':
            return max(0, min(1, -score / 2))
        elif label == 'positive':
            return 0
        else:
            return 0.1

    def _ml_score(self, text: str) -> float:
        """Get ML model prediction score"""
        try:
            if self.vectorizer and self.model:
                X = self.vectorizer.transform([text])
                proba = self.model.predict_proba(X)[0]
                return proba[1] if len(proba) > 1 else 0
        except Exception as e:
            logger.error(f"ML prediction error: {str(e)}")

        return 0

    def _get_risk_level(self, score: float) -> str:
        """Get risk level from score"""
        if score >= self.thresholds['critical']:
            return 'critical'
        elif score >= self.thresholds['high']:
            return 'high'
        elif score >= self.thresholds['medium']:
            return 'medium'
        else:
            return 'low'

    def _get_matched_keywords(self, text: str) -> List[str]:
        """Get keywords that matched"""
        matched = []
        for keyword in self.crisis_keywords:
            if keyword in text:
                matched.append(keyword)
        return matched

    def get_escalation_message(self, risk_level: str) -> str:
        """Get appropriate escalation message based on risk level"""
        messages = {
            'critical': "I'm very concerned about what you're sharing. Your safety is the most important thing right now. I want to connect you with a trained crisis volunteer who can provide immediate support. Would that be okay?",
            'high': "I'm hearing that you're going through an extremely difficult time. I think it would be helpful to connect you with one of our trained volunteers who can provide additional support. Would you like me to arrange that for you?",
            'medium': "Thank you for sharing this with me. What you're going through sounds challenging. Would you like to talk to a trained volunteer who can help work through these feelings with you?",
            'low': "I hear that you're going through a difficult time. I'm here to listen and support you. Would you like to talk about what's bothering you?"
        }
        return messages.get(risk_level, messages['low'])