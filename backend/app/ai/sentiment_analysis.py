"""
Sentiment Analyzer - Analyze sentiment from text
"""
import torch
from transformers import RobertaTokenizer, RobertaForSequenceClassification
import joblib
import re
from typing import Dict, Any, List
from app.utils.logger import get_logger

logger = get_logger(__name__)

class SentimentAnalyzer:
    """Analyze sentiment from text"""

    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.label_encoder = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.load_model()

        # Simple rule-based fallback
        self.positive_words = [
            'good', 'great', 'happy', 'joy', 'excellent', 'wonderful', 'amazing',
            'fantastic', 'awesome', 'glad', 'pleased', 'delighted', 'positive'
        ]
        self.negative_words = [
            'bad', 'sad', 'depressed', 'anxious', 'angry', 'upset', 'terrible',
            'awful', 'horrible', 'miserable', 'hopeless', 'worthless', 'pain'
        ]
        self.intensifiers = {
            'very': 1.5, 'extremely': 2.0, 'really': 1.3, 'so': 1.3,
            'absolutely': 1.8, 'completely': 1.6, 'totally': 1.5
        }
        self.negations = {'not', 'no', 'never', 'nothing', "don't", "doesn't", "can't"}

    def load_model(self):
        """Load trained model if available"""
        try:
            self.tokenizer = RobertaTokenizer.from_pretrained('app/ai/models/sentiment_model')
            self.model = RobertaForSequenceClassification.from_pretrained('app/ai/models/sentiment_model')
            self.model.to(self.device)
            self.model.eval()
            self.label_encoder = joblib.load('app/ai/models/sentiment_model/label_encoder.pkl')
            logger.info("Sentiment analysis model loaded")
        except Exception as e:
            logger.warning(f"Could not load sentiment model: {str(e)}")
            self.model = None

    def analyze(self, text: str, language: str = 'en') -> Dict[str, Any]:
        """Analyze sentiment of text"""
        text_lower = text.lower()

        # Try ML model first
        if self.model:
            ml_result = self._ml_analyze(text)
            if ml_result['confidence'] > 0.7:
                return ml_result

        # Fallback to rule-based
        return self._rule_based_analyze(text_lower)

    def _ml_analyze(self, text: str) -> Dict[str, Any]:
        """Analyze using ML model"""
        try:
            inputs = self.tokenizer(
                text,
                return_tensors='pt',
                truncation=True,
                padding=True,
                max_length=256
            ).to(self.device)

            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.softmax(logits, dim=1)
                pred_class = torch.argmax(probabilities, dim=1).item()
                confidence = probabilities[0][pred_class].item()

            sentiment = self.label_encoder.inverse_transform([pred_class])[0]

            # Convert to score between -1 and 1
            if sentiment == 'positive':
                score = confidence
            elif sentiment == 'negative':
                score = -confidence
            else:
                score = 0

            return {
                'label': sentiment,
                'score': round(score, 3),
                'confidence': round(confidence, 3),
                'source': 'ml'
            }
        except Exception as e:
            logger.error(f"ML sentiment error: {str(e)}")
            return {'label': 'neutral', 'score': 0, 'confidence': 0, 'source': 'ml'}

    def _rule_based_analyze(self, text: str) -> Dict[str, Any]:
        """Analyze using keyword matching"""
        words = text.split()
        score = 0
        word_count = 0
        negated = False

        for i, word in enumerate(words):
            # Check for negation
            if word in self.negations:
                negated = True
                continue

            # Check for intensifier
            intensity = self.intensifiers.get(word, 1.0)

            # Check sentiment
            if word in self.positive_words:
                val = intensity
                if negated:
                    val = -val
                score += val
                word_count += 1
            elif word in self.negative_words:
                val = -intensity
                if negated:
                    val = -val
                score += val
                word_count += 1

            # Reset negation after a few words
            if i > 0 and words[i-1] in self.negations:
                negated = False

        if word_count > 0:
            normalized_score = max(-1, min(1, score / word_count))
        else:
            normalized_score = 0

        if normalized_score > 0.3:
            label = 'positive'
        elif normalized_score < -0.3:
            label = 'negative'
        else:
            label = 'neutral'

        return {
            'label': label,
            'score': round(normalized_score, 3),
            'confidence': round(abs(normalized_score), 3),
            'source': 'rule'
        }

    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Analyze multiple texts"""
        return [self.analyze(text) for text in texts]

    def get_sentiment_summary(self, sentiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get summary of multiple sentiment analyses"""
        if not sentiments:
            return {'avg_score': 0, 'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}

        total = len(sentiments)
        positive = sum(1 for s in sentiments if s['label'] == 'positive')
        negative = sum(1 for s in sentiments if s['label'] == 'negative')
        neutral = total - positive - negative
        avg_score = sum(s['score'] for s in sentiments) / total

        return {
            'avg_score': round(avg_score, 3),
            'positive': positive,
            'negative': negative,
            'neutral': neutral,
            'total': total,
            'positive_rate': round(positive / total * 100, 1),
            'negative_rate': round(negative / total * 100, 1)
        }