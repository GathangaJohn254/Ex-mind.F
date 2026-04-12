"""
Emotion Recognition - Detect emotions from text
"""
import re
from typing import Dict, List, Any
from collections import Counter
from app.utils.logger import get_logger

logger = get_logger(__name__)

class EmotionRecognizer:
    """Recognize emotions from text"""

    def __init__(self):
        self.emotion_keywords = {
            'joy': ['happy', 'joy', 'excited', 'wonderful', 'great', 'amazing', 'glad', 'pleased', 'delighted'],
            'sadness': ['sad', 'depressed', 'down', 'unhappy', 'miserable', 'gloomy', 'heartbroken', 'grief'],
            'anger': ['angry', 'mad', 'furious', 'irritated', 'frustrated', 'annoyed', 'rage', 'upset'],
            'fear': ['scared', 'afraid', 'terrified', 'fearful', 'anxious', 'worried', 'nervous', 'panic'],
            'anxiety': ['anxious', 'anxiety', 'nervous', 'worry', 'stress', 'overwhelmed', 'panic', 'uneasy'],
            'calm': ['calm', 'peaceful', 'relaxed', 'serene', 'tranquil', 'composed', 'collected'],
            'hope': ['hope', 'hopeful', 'optimistic', 'positive', 'encouraged', 'looking forward'],
            'gratitude': ['grateful', 'thankful', 'appreciate', 'blessed', 'fortunate', 'thank you']
        }

        # Emotion intensity modifiers
        self.intensifiers = {
            'very': 1.5, 'extremely': 2.0, 'really': 1.3, 'so': 1.3,
            'absolutely': 1.8, 'completely': 1.6, 'totally': 1.5
        }

        # Negation words
        self.negations = {'not', 'no', 'never', 'nothing', "don't", "doesn't", "can't"}

    def recognize(self, text: str, sentiment: Dict = None) -> Dict[str, Any]:
        """Recognize primary emotions from text"""
        text_lower = text.lower()
        words = text_lower.split()

        # Score each emotion
        emotion_scores = {emotion: 0.0 for emotion in self.emotion_keywords}

        # Track negation context
        negated = False

        for i, word in enumerate(words):
            # Check for negation
            if word in self.negations:
                negated = True
                continue

            # Check for intensifier
            intensity = self.intensifiers.get(word, 1.0)

            # Match with emotions
            for emotion, keywords in self.emotion_keywords.items():
                if word in keywords:
                    score = intensity
                    if negated:
                        score = -score
                    emotion_scores[emotion] += score

            # Reset negation after a few words
            if i > 0 and words[i-1] in self.negations:
                negated = False

        # Normalize scores
        max_score = max(emotion_scores.values()) if emotion_scores.values() else 0
        if max_score > 0:
            for emotion in emotion_scores:
                emotion_scores[emotion] = round(emotion_scores[emotion] / max_score, 3)

        # Get primary emotion
        primary_emotion = max(emotion_scores, key=emotion_scores.get) if max_score > 0 else 'neutral'

        # Get secondary emotions
        sorted_emotions = sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)
        secondary_emotions = [e for e, s in sorted_emotions[1:3] if s > 0.3]

        return {
            'primary_emotion': primary_emotion,
            'secondary_emotions': secondary_emotions,
            'scores': emotion_scores,
            'intensity': max_score
        }

    def get_emotion_intensity(self, text: str) -> float:
        """Get overall emotional intensity"""
        text_lower = text.lower()

        # Count emotional words
        emotion_count = 0
        for keywords in self.emotion_keywords.values():
            for keyword in keywords:
                if keyword in text_lower:
                    emotion_count += 1

        # Normalize
        words = len(text_lower.split())
        if words == 0:
            return 0

        intensity = min(1.0, emotion_count / (words / 3))
        return round(intensity, 2)

    def detect_emotional_change(self, previous: Dict, current: Dict) -> Dict[str, Any]:
        """Detect changes in emotional state"""
        if not previous:
            return {'changed': False, 'from': None, 'to': None, 'magnitude': 0}

        prev_emotion = previous.get('primary_emotion')
        curr_emotion = current.get('primary_emotion')

        if prev_emotion != curr_emotion:
            magnitude = abs(previous.get('scores', {}).get(curr_emotion, 0) -
                          current.get('scores', {}).get(prev_emotion, 0))
            return {
                'changed': True,
                'from': prev_emotion,
                'to': curr_emotion,
                'magnitude': round(magnitude, 2)
            }

        return {'changed': False, 'from': prev_emotion, 'to': curr_emotion, 'magnitude': 0}