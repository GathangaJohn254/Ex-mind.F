"""
Test AI Service
"""
import pytest
from unittest.mock import patch, MagicMock
from app.services.ai_service import AIService
from app.models.conversation import Conversation

class TestAIService:
    """Test AI Service"""

    @pytest.fixture
    def service(self):
        """Create AI service instance"""
        return AIService()

    def test_process_message_success(self, service, test_user):
        """Test processing a message"""
        with patch('app.services.ai_service.AIService._get_or_create_conversation') as mock_conv:
            mock_conv.return_value = MagicMock(
                add_message=MagicMock(),
                session_id='sess123',
                conv_id=1,
                sentiment_scores=[]
            )
            
            result = service.process_message(test_user.user_id, 'Hello, how are you?')
            
            assert result['success'] == True
            assert 'response' in result
            assert result['crisis_detected'] == False

    def test_process_message_crisis(self, service, test_user):
        """Test processing a crisis message"""
        with patch('app.services.ai_service.AIService._get_or_create_conversation') as mock_conv:
            mock_conv.return_value = MagicMock(
                add_message=MagicMock(),
                session_id='sess123',
                conv_id=1,
                sentiment_scores=[],
                crisis_flags=[]
            )
            
            result = service.process_message(test_user.user_id, 'I want to kill myself')
            
            assert result['success'] == True
            assert result['crisis_detected'] == True

    def test_get_or_create_conversation_existing(self, service, test_user, test_conversation):
        """Test getting existing conversation"""
        result = service._get_or_create_conversation(test_user.user_id, test_conversation.session_id)
        
        assert result.conv_id == test_conversation.conv_id

    def test_get_or_create_conversation_new(self, service, test_user):
        """Test creating new conversation"""
        result = service._get_or_create_conversation(test_user.user_id)
        
        assert result is not None
        assert result.user_id == test_user.user_id
        assert result.conversation_type == 'ai'
        assert result.status == 'active'

    def test_calculate_average_sentiment(self, service):
        """Test sentiment average calculation"""
        sentiments = [
            {'score': 0.5},
            {'score': 0.3},
            {'score': -0.2}
        ]
        
        avg = service._calculate_average_sentiment(sentiments)
        
        assert avg == 0.2