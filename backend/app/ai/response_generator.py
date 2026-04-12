"""
Response Generator - Generate appropriate AI responses
"""
import random
from typing import Dict, Any, List
from datetime import datetime
from app.utils.logger import get_logger

logger = get_logger(__name__)

class ResponseGenerator:
    """Generate appropriate responses based on context"""

    def __init__(self):
        self.response_templates = self._init_templates()

    def _init_templates(self) -> Dict[str, List[str]]:
        """Initialize response templates by intent"""
        return {
            'greeting': [
                "Hello! How are you feeling today?",
                "Hi there! I'm here to listen. What's on your mind?",
                "Hello! How can I support you today?",
                "Hi! I'm glad you're here. How are you doing?",
                "Hello! Let's talk. What would you like to share?"
            ],
            'mood_report': [
                "Thank you for sharing how you're feeling. What do you think is contributing to that mood?",
                "I hear that. Would you like to explore what's influencing your mood?",
                "Thanks for letting me know. How has your day been overall?",
                "I appreciate you sharing that. What would help you feel better right now?"
            ],
            'anxiety': [
                "I hear that you're feeling anxious. That's a common experience. Would you like to try a breathing exercise to help calm your nerves?",
                "Anxiety can be overwhelming. Let's take a moment to breathe together. Would that help?",
                "I understand anxiety can be difficult. What usually helps you when you feel this way?",
                "Feeling anxious is tough. Would you like to talk through what's causing the anxiety?"
            ],
            'depression': [
                "I'm sorry you're feeling this way. You're not alone. Would you like to talk more about what's going on?",
                "Depression can feel heavy. I'm here with you. What would be most helpful right now?",
                "Thank you for sharing that with me. Sometimes talking about it can help. Would you like to explore this further?",
                "I hear that you're going through a difficult time. What kind of support would be most helpful?"
            ],
            'stress': [
                "Stress can really take a toll. Would you like to try a relaxation exercise?",
                "I hear you're feeling stressed. Let's think about what might help reduce that pressure.",
                "Stress is your body's response to demands. Would you like to explore some stress management techniques?",
                "I understand stress can feel overwhelming. What's one thing you could do today to give yourself a break?"
            ],
            'therapy_request': [
                "I can help connect you with a volunteer for a session. Would you like to schedule an appointment?",
                "Talking with a trained volunteer can be helpful. Would you like me to help arrange a session?",
                "I can assist with booking a session. What type of support are you looking for?",
                "Let's get you connected with a volunteer. What's your availability for a session?"
            ],
            'crisis': [
                "I'm concerned about what you're sharing. Your safety is important. Would you like to talk to a trained crisis volunteer right now?",
                "Thank you for telling me this. Let's get you the support you need. Can I connect you with a volunteer?",
                "I hear that you're going through a very difficult time. I'm here to help. Would you like immediate support from a volunteer?",
                "What you're sharing is serious. Let's make sure you get the support you need. Can I connect you with someone who can help right away?"
            ],
            'help_request': [
                "I'm here to help. What kind of support are you looking for?",
                "I'd be happy to help. Can you tell me more about what you need?",
                "I'll do my best to support you. What's on your mind?",
                "Let's work through this together. What would be most helpful right now?"
            ],
            'gratitude': [
                "You're very welcome! I'm glad I could help. Is there anything else you'd like to talk about?",
                "I appreciate that! Remember, I'm always here when you need to talk. How are you feeling now?",
                "Thank you! It means a lot to hear that. What would you like to explore next?",
                "I'm glad I could support you. How can I help further?"
            ],
            'checkin': [
                "Thanks for checking in! How has your day been so far?",
                "I'm glad you're here. How are you feeling today?",
                "Let's take a moment to reflect. How has your week been going?",
                "Thanks for connecting. What would be most helpful to talk about today?"
            ],
            'exercise_request': [
                "Let's try a simple breathing exercise. Take a deep breath in... and slowly out. How does that feel?",
                "Would you like to try a quick mindfulness exercise? Let's take a moment to focus on your breathing.",
                "I can suggest a grounding exercise. Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste.",
                "Let's try a relaxation technique. Close your eyes and take three deep breaths... How do you feel?"
            ],
            'general': [
                "Thank you for sharing. Would you like to tell me more?",
                "I hear you. How does that make you feel?",
                "I'm listening. What else is on your mind?",
                "That's helpful to know. What would you like to explore next?",
                "I appreciate you sharing that with me. What support would be most helpful right now?"
            ]
        }

    def generate(self, message: str, intent: Dict, sentiment: Dict,
                 emotion: Dict, crisis: Dict, context: Dict,
                 language: str = 'en') -> Dict[str, Any]:
        """Generate appropriate response"""

        # Handle crisis first (highest priority)
        if crisis.get('is_crisis'):
            risk_level = crisis.get('risk_level', 'medium')
            response_text = self._get_crisis_response(risk_level)
            suggestions = ['Connect with volunteer', 'Emergency contacts', 'Safety plan']
            return {
                'text': response_text,
                'suggestions': suggestions,
                'type': 'crisis_response'
            }

        # Get personalized greeting based on time of day
        hour = datetime.now().hour
        if hour < 12:
            time_greeting = "Good morning"
        elif hour < 17:
            time_greeting = "Good afternoon"
        else:
            time_greeting = "Good evening"

        # Get user name if available
        user_info = context.get('user_info', {})
        user_name = user_info.get('first_name')
        if user_name:
            greeting = f"{time_greeting}, {user_name}"
        else:
            greeting = time_greeting

        # Get intent-based response
        intent_name = intent.get('intent', 'general')
        templates = self.response_templates.get(intent_name, self.response_templates['general'])
        base_response = random.choice(templates)

        # Personalize with greeting if appropriate
        if intent_name == 'greeting':
            response_text = greeting + " " + base_response
        else:
            response_text = base_response

        # Add sentiment-aware adjustments
        sentiment_label = sentiment.get('label', 'neutral')
        if sentiment_label == 'negative':
            response_text += " I'm here to support you through this."

        # Add suggestions
        suggestions = self._get_suggestions(intent_name, crisis)

        return {
            'text': response_text,
            'suggestions': suggestions,
            'type': 'conversation'
        }

    def _get_crisis_response(self, risk_level: str) -> str:
        """Get crisis-specific response"""
        if risk_level == 'critical':
            return "I'm very concerned about what you're sharing. Your safety is the most important thing right now. I want to connect you with a trained crisis volunteer who can provide immediate support. Would that be okay?"
        elif risk_level == 'high':
            return "I'm hearing that you're going through an extremely difficult time. I think it would be helpful to connect you with one of our trained volunteers who can provide additional support. Would you like me to arrange that for you?"
        elif risk_level == 'medium':
            return "Thank you for sharing this with me. What you're going through sounds challenging. Would you like to talk to a trained volunteer who can help work through these feelings with you?"
        else:
            return "I hear that you're going through a difficult time. I'm here to listen and support you. Would you like to talk about what's bothering you?"

    def _get_suggestions(self, intent: str, crisis: Dict) -> List[str]:
        """Get relevant suggestions based on intent"""
        suggestions = {
            'anxiety': ['Breathing exercise', 'Grounding technique', 'Talk about it'],
            'depression': ['Talk about feelings', 'Mood boosting activities', 'Self-care ideas'],
            'stress': ['Relaxation exercise', 'Time management tips', 'Take a break'],
            'crisis': ['Connect with volunteer', 'Emergency contacts', 'Safety plan'],
            'mood_report': ['Explore feelings', 'Track mood', 'Coping strategies'],
            'general': ['Keep talking', 'Try an exercise', 'View resources']
        }

        if crisis.get('is_crisis'):
            return suggestions['crisis']

        return suggestions.get(intent, suggestions['general'])