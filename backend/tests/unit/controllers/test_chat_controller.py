"""
Test Chat Controller
"""
import pytest
import json
from unittest.mock import patch, MagicMock
from flask import Flask
from app.controllers.chat_controller import ChatController

class TestChatController:
    """Test Chat Controller"""

    @pytest.fixture
    def controller(self):
        """Create chat controller instance"""
        return ChatController()

    @pytest.fixture
    def app(self):
        """Create Flask app for testing"""
        app = Flask(__name__)
        app.config['TESTING'] = True
        return app

    @patch('app.services.chat_service.ChatService.send_message')
    def test_send_message_success(self, mock_send, controller, app):
        """Test sending a message"""
        mock_send.return_value = {
            'success': True,
            'response': 'Hello! How can I help you?',
            'conversation_id': 1,
            'session_id': 'session123',
            'crisis_detected': False
        }
        
        with app.test_request_context(json={'message': 'Hello'}):
            # Mock JWT identity
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.send_message()
                data = json.loads(response[0].data)
                assert response[1] == 200
                assert data['success'] == True
                assert 'response' in data['data']

    @patch('app.services.chat_service.ChatService.send_message')
    def test_send_message_missing_field(self, mock_send, controller, app):
        """Test sending message with missing field"""
        with app.test_request_context(json={}):
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.send_message()
                data = json.loads(response[0].data)
                assert response[1] == 400
                assert 'message' in data['message'].lower()

    @patch('app.services.chat_service.ChatService.get_conversations')
    def test_get_conversations(self, mock_get, controller, app):
        """Test getting conversations"""
        mock_get.return_value = {
            'success': True,
            'conversations': [{'conv_id': 1, 'session_id': 'sess123'}],
            'pagination': {'page': 1, 'total': 1}
        }
        
        with app.test_request_context():
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.get_conversations()
                data = json.loads(response[0].data)
                assert response[1] == 200
                assert data['success'] == True

    @patch('app.services.chat_service.ChatService.get_conversation')
    def test_get_conversation_not_found(self, mock_get, controller, app):
        """Test getting non-existent conversation"""
        mock_get.return_value = {'success': False, 'error': 'NOT_FOUND', 'message': 'Conversation not found'}
        
        with app.test_request_context():
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.get_conversation(999)
                data = json.loads(response[0].data)
                assert response[1] == 404
                assert data['success'] == False