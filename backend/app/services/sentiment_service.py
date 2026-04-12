"""
Sentiment Service - Text sentiment analysis
"""
import re
from typing import Dict, Any, List
from collections import Counter

from app.utils.logger import get_logger

logger = get_logger(__name__)

class SentimentService:
    """Service for sentiment analysis of text"""

    # Emotional intensity words
    INTENSIFIERS = {
        'very': 1.5,
        'extremely': 2.0,
        'really': 1.3,
        'so': 1.3,
        'too': 1.2,
        'absolutely': 1.8,
        'completely': 1.6,
        'totally': 1.5,
        'quite': 1.2,
        'rather': 1.1
    }

    # Negative sentiment words
    NEGATIVE_WORDS = {
        # Strong negative (score -2)
        'devastated': -2.0,
        'hopeless': -2.0,
        'worthless': -2.0,
        'suicidal': -2.0,
        'despair': -2.0,
        'miserable': -2.0,
        'terrible': -2.0,
        'awful': -2.0,
        'horrible': -2.0,
        
        # Medium negative (score -1)
        'sad': -1.0,
        'depressed': -1.0,
        'anxious': -1.0,
        'stressed': -1.0,
        'angry': -1.0,
        'frustrated': -1.0,
        'lonely': -1.0,
        'tired': -1.0,
        'overwhelmed': -1.0,
        'scared': -1.0,
        'worried': -1.0,
        'upset': -1.0,
        
        # Mild negative (score -0.5)
        'bad': -0.5,
        'down': -0.5,
        'low': -0.5,
        'unhappy': -0.5,
        'disappointed': -0.5,
        'confused': -0.5,
        'tired': -0.5,
        'bored': -0.5
    }

    # Positive sentiment words
    POSITIVE_WORDS = {
        # Strong positive (score +2)
        'amazing': 2.0,
        'wonderful': 2.0,
        'fantastic': 2.0,
        'excellent': 2.0,
        'incredible': 2.0,
        'perfect': 2.0,
        'brilliant': 2.0,
        'overjoyed': 2.0,
        'ecstatic': 2.0,
        
        # Medium positive (score +1)
        'happy': 1.0,
        'good': 1.0,
        'great': 1.0,
        'positive': 1.0,
        'excited': 1.0,
        'grateful': 1.0,
        'thankful': 1.0,
        'hopeful': 1.0,
        'calm': 1.0,
        'relaxed': 1.0,
        'peaceful': 1.0,
        
        # Mild positive (score +0.5)
        'okay': 0.5,
        'fine': 0.5,
        'alright': 0.5,
        'nice': 0.5,
        'better': 0.5,
        'improving': 0.5
    }

    # Negation words
    NEGATIONS = {'not', 'no', 'never', 'nothing', 'none', 'nor', "don't", "doesn't", "didn't", "can't", "won't", "wouldn't", "shouldn't", "couldn't"}

    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text
        Returns: {
            'score': float (-1 to 1),
            'label': str (positive, negative, neutral),
            'emotions': list,
            'keywords': list,
            'intensity': float
        }
        """
        if not text or not text.strip():
            return {
                'score': 0,
                'label': 'neutral',
                'emotions': [],
                'keywords': [],
                'intensity': 0
            }

        # Clean and tokenize
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)

        # Track negation context
        negated = False
        total_score = 0
        matched_words = []
        emotion_counts = Counter()

        for i, word in enumerate(words):
            # Check for negation
            if word in self.NEGATIONS:
                negated = True
                continue

            # Check for intensifier
            intensity = self.INTENSIFIERS.get(word, 1.0)

            # Check sentiment
            if word in self.NEGATIVE_WORDS:
                score = self.NEGATIVE_WORDS[word] * intensity
                if negated:
                    score = -score  # Negation flips sentiment
                total_score += score
                matched_words.append(word)
                emotion_counts[self._get_emotion_from_word(word)] += 1

            elif word in self.POSITIVE_WORDS:
                score = self.POSITIVE_WORDS[word] * intensity
                if negated:
                    score = -score
                total_score += score
                matched_words.append(word)
                emotion_counts[self._get_emotion_from_word(word)] += 1

            # Reset negation after a few words (simple approach)
            if i > 0 and words[i-1] in self.NEGATIONS:
                negated = False

        # Calculate final score (-1 to 1)
        if matched_words:
            normalized_score = total_score / len(matched_words)
            normalized_score = max(-1, min(1, normalized_score))
        else:
            normalized_score = 0

        # Determine label
        if normalized_score > 0.3:
            label = 'positive'
        elif normalized_score < -0.3:
            label = 'negative'
        else:
            label = 'neutral'

        # Get top emotions
        emotions = [emotion for emotion, count in emotion_counts.most_common(3)]

        return {
            'score': round(normalized_score, 3),
            'label': label,
            'emotions': emotions,
            'keywords': list(set(matched_words[:10])),
            'intensity': abs(normalized_score),
            'word_count': len(words)
        }

    def _get_emotion_from_word(self, word: str) -> str:
        """Map sentiment words to emotions"""
        emotion_map = {
            'happy': 'joy',
            'joyful': 'joy',
            'excited': 'excitement',
            'grateful': 'gratitude',
            'sad': 'sadness',
            'depressed': 'sadness',
            'hopeless': 'sadness',
            'angry': 'anger',
            'frustrated': 'anger',
            'anxious': 'anxiety',
            'worried': 'anxiety',
            'scared': 'fear',
            'afraid': 'fear',
            'calm': 'calm',
            'peaceful': 'calm',
            'relaxed': 'calm'
        }
        return emotion_map.get(word, 'neutral')

    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Analyze multiple texts"""
        return [self.analyze(text) for text in texts]

    def get_sentiment_trend(self, sentiments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate trend from multiple sentiment analyses"""
        if not sentiments:
            return {'trend': 'stable', 'change': 0, 'direction': 'neutral'}

        scores = [s['score'] for s in sentiments]
        avg_score = sum(scores) / len(scores)

        if len(scores) > 1:
            last_5 = scores[-5:] if len(scores) >= 5 else scores
            recent_avg = sum(last_5) / len(last_5)
            change = recent_avg - avg_score

            if change > 0.2:
                trend = 'improving'
                direction = 'positive'
            elif change < -0.2:
                trend = 'declining'
                direction = 'negative'
            else:
                trend = 'stable'
                direction = 'neutral'
        else:
            trend = 'stable'
            direction = 'neutral'
            change = 0

        return {
            'trend': trend,
            'change': round(change, 3),
            'direction': direction,
            'average_score': round(avg_score, 3),
            'sample_size': len(scores)
        }