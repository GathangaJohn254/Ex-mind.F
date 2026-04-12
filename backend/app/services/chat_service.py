"""
Chat Service - Message handling and conversation management
"""
from datetime import datetime
from typing import Dict, Any, List
from flask_socketio import emit

from app.extensions import db, socketio
from app.models.conversation import Conversation
from app.models.user import User
from app.services.ai_service import AIService
from app.services.crisis_detection_service import CrisisDetectionService
from app.utils.logger import get_logger

logger = get_logger(__name__)

class ChatService:
    """Service for chat operations"""

    def __init__(self):
        self.ai_service = AIService()
        self.crisis_detection = CrisisDetectionService()

    def send_message(self, user_id: int, message: str, conversation_id: int = None) -> Dict[str, Any]:
        """Send a message in conversation"""
        try:
            # Get or create conversation
            if conversation_id:
                conversation = Conversation.query.get(conversation_id)
                if not conversation or conversation.user_id != user_id:
                    return {'success': False, 'error': 'CONVERSATION_NOT_FOUND', 'message': 'Conversation not found'}
            else:
                conversation = self._create_conversation(user_id)

            # Add user message
            conversation.add_message('user', message)

            # Process with AI
            ai_result = self.ai_service.process_message(user_id, message, conversation.session_id)

            if ai_result['success']:
                return {
                    'success': True,
                    'message': {
                        'content': ai_result['response'],
                        'sender': 'ai',
                        'timestamp': datetime.utcnow().isoformat()
                    },
                    'conversation_id': conversation.conv_id,
                    'session_id': conversation.session_id,
                    'crisis_detected': ai_result.get('crisis_detected', False)
                }
            else:
                return ai_result

        except Exception as e:
            logger.error(f"Send message error: {str(e)}")
            return {'success': False, 'error': 'SEND_FAILED', 'message': 'Failed to send message'}

    def _create_conversation(self, user_id: int) -> Conversation:
        """Create a new conversation"""
        import uuid
        session_id = str(uuid.uuid4())

        conversation = Conversation(
            user_id=user_id,
            session_id=session_id,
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

    def _get_welcome_message(self) -> str:
        """Get welcome message"""
        hour = datetime.utcnow().hour

        if hour < 12:
            time_msg = "Good morning"
        elif hour < 17:
            time_msg = "Good afternoon"
        else:
            time_msg = "Good evening"

        return (f"{time_msg}! I'm Ex-Mind, your AI wellness companion. "
                "I'm here to listen, support you, and help you navigate your mental health journey. "
                "How are you feeling today?")

    def get_conversations(self, user_id: int, page: int = 1, per_page: int = 20) -> dict:
        """Get user's conversations"""
        query = Conversation.query.filter_by(user_id=user_id).order_by(
            Conversation.created_at.desc()
        )

        paginated = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'conversations': [c.to_dict() for c in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_conversation(self, conversation_id: int, user_id: int) -> dict:
        """Get a specific conversation with messages"""
        conversation = Conversation.query.filter_by(
            conv_id=conversation_id,
            user_id=user_id
        ).first()

        if not conversation:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Conversation not found'}

        return {
            'success': True,
            'conversation': {
                'id': conversation.conv_id,
                'session_id': conversation.session_id,
                'type': conversation.conversation_type,
                'status': conversation.status,
                'messages': conversation.messages,
                'started_at': conversation.started_at.isoformat() if conversation.started_at else None,
                'ended_at': conversation.ended_at.isoformat() if conversation.ended_at else None
            }
        }

    def end_conversation(self, conversation_id: int, user_id: int) -> dict:
        """End a conversation"""
        conversation = Conversation.query.filter_by(
            conv_id=conversation_id,
            user_id=user_id
        ).first()

        if not conversation:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Conversation not found'}

        conversation.end_conversation()
        db.session.commit()

        return {
            'success': True,
            'message': 'Conversation ended'
        }

    @socketio.on('chat_message')
    def handle_chat_message(self, data):
        """Handle real-time chat message via WebSocket"""
        user_id = data.get('user_id')
        message = data.get('message')
        conversation_id = data.get('conversation_id')

        result = self.send_message(user_id, message, conversation_id)

        emit('message_response', result)

    def volunteer_send_message(self, volunteer_id: int, user_id: int,
                               message: str, conversation_id: int = None) -> dict:
        """Volunteer sends message to user"""
        try:
            if conversation_id:
                conversation = Conversation.query.get(conversation_id)
                if not conversation:
                    return {'success': False, 'error': 'NOT_FOUND', 'message': 'Conversation not found'}
            else:
                # Create volunteer conversation
                import uuid
                conversation = Conversation(
                    user_id=user_id,
                    session_id=str(uuid.uuid4()),
                    conversation_type='volunteer',
                    status='active',
                    messages=[],
                    volunteer_id=volunteer_id
                )
                db.session.add(conversation)
                db.session.commit()

            # Add volunteer message
            conversation.add_message('volunteer', message)

            # Trigger notification to user
            from app.services.notification_service import NotificationService
            notification_service = NotificationService()
            notification_service.send_push_notification(
                user_id,
                "New Message from Volunteer",
                "You have a new message from your support volunteer"
            )

            return {
                'success': True,
                'message': {
                    'content': message,
                    'sender': 'volunteer',
                    'timestamp': datetime.utcnow().isoformat()
                },
                'conversation_id': conversation.conv_id
            }

        except Exception as e:
            logger.error(f"Volunteer send message error: {str(e)}")
            return {'success': False, 'error': 'SEND_FAILED', 'message': 'Failed to send message'}