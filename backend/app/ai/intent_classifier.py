"""
Intent Classifier - Classify user intent from text
"""
import torch
from transformers import BertTokenizer, BertForSequenceClassification
import joblib
import numpy as np
from typing import Dict, Any
from app.utils.logger import get_logger

logger = get_logger(__name__)

class IntentClassifier:
    """Classify user intent from messages"""

    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.label_encoder = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.load_model()

        # Simple rule-based fallback intents
        self.intent_keywords = {
            'greeting': ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening'],
            'mood_report': ['feeling', 'mood', 'feel', 'emotion', 'i feel', 'i am feeling'],
            'anxiety': ['anxious', 'anxiety', 'nervous', 'worry', 'panic', 'stressed'],
            'depression': ['depressed', 'depression', 'hopeless', 'worthless', 'empty', 'sad'],
            'stress': ['stress', 'overwhelmed', 'pressure', 'burnout', 'tired'],
            'therapy_request': ['therapy', 'therapist', 'counselor', 'session', 'appointment'],
            'crisis': ['crisis', 'emergency', 'suicide', 'kill myself', 'self harm', 'help me'],
            'help_request': ['help', 'advice', 'suggestion', 'what should i do'],
            'gratitude': ['thank', 'appreciate', 'grateful', 'thanks'],
            'checkin': ['check in', 'daily check', 'wellness', 'how am i'],
            'exercise_request': ['exercise', 'breathing', 'meditation', 'activity', 'practice'],
            'general': []
        }

    def load_model(self):
        """Load trained model if available"""
        try:
            self.tokenizer = BertTokenizer.from_pretrained('app/ai/models/intent_model')
            self.model = BertForSequenceClassification.from_pretrained('app/ai/models/intent_model')
            self.model.to(self.device)
            self.model.eval()
            self.label_encoder = joblib.load('app/ai/models/intent_model/label_encoder.pkl')
            logger.info("Intent classification model loaded")
        except Exception as e:
            logger.warning(f"Could not load intent model: {str(e)}")
            self.model = None

    def classify(self, text: str, language: str = 'en') -> Dict[str, Any]:
        """Classify user intent"""
        text_lower = text.lower()

        # Try ML model first
        if self.model:
            ml_result = self._ml_classify(text)
            if ml_result['confidence'] > 0.7:
                return ml_result

        # Fallback to rule-based
        return self._rule_based_classify(text_lower)

    def _ml_classify(self, text: str) -> Dict[str, Any]:
        """Classify using ML model"""
        try:
            inputs = self.tokenizer(
                text,
                return_tensors='pt',
                truncation=True,
                padding=True,
                max_length=128
            ).to(self.device)

            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.softmax(logits, dim=1)
                pred_class = torch.argmax(probabilities, dim=1).item()
                confidence = probabilities[0][pred_class].item()

            intent = self.label_encoder.inverse_transform([pred_class])[0]

            return {
                'intent': intent,
                'confidence': confidence,
                'source': 'ml'
            }
        except Exception as e:
            logger.error(f"ML classification error: {str(e)}")
            return {'intent': 'general', 'confidence': 0, 'source': 'ml'}

    def _rule_based_classify(self, text: str) -> Dict[str, Any]:
        """Classify using keyword matching"""
        scores = {}

        for intent, keywords in self.intent_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    score += 1
            if score > 0:
                scores[intent] = score / len(keywords) if len(keywords) > 0 else 0

        if scores:
            best_intent = max(scores, key=scores.get)
            confidence = min(1.0, scores[best_intent] * 2)
            return {
                'intent': best_intent,
                'confidence': confidence,
                'source': 'rule'
            }

        return {
            'intent': 'general',
            'confidence': 0.5,
            'source': 'rule'
        }