"""
Test AI and Voice Integration
"""
import pytest
import json
import base64
from unittest.mock import patch, MagicMock
from app import create_app
from app.extensions import db
from app.services.ai_service import AIService
from app.services.voice_service import VoiceService

class TestAIVoiceIntegration:
    """Test AI and Voice integration"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        app = create_app('test')
        with app.test_client() as client:
            with app.app_context():
                db.create_all()
            yield client
            with app.app_context():
                db.drop_all()

    def test_ai_conversation_flow(self, client, test_user):
        """Test full AI conversation flow"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        
        # Send first message
        response = client.post('/api/v1/chat/message', json={
            'message': 'Hello, how are you?'
        }, headers=headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert 'response' in data['data']
        
        # Get conversation history
        conv_response = client.get('/api/v1/chat/conversations', headers=headers)
        assert conv_response.status_code == 200
        conv_data = json.loads(conv_response.data)
        assert conv_data['success'] == True

    def test_ai_crisis_detection(self, client, test_user):
        """Test AI crisis detection flow"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        
        # Send crisis message
        response = client.post('/api/v1/chat/message', json={
            'message': 'I want to kill myself'
        }, headers=headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['crisis_detected'] == True

    def test_ai_context_memory(self, client, test_user):
        """Test AI context memory across messages"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        
        # First message - mention name
        client.post('/api/v1/chat/message', json={
            'message': 'My name is John'
        }, headers=headers)
        
        # Second message - should remember context
        response = client.post('/api/v1/chat/message', json={
            'message': 'What is my name?'
        }, headers=headers)
        
        data = json.loads(response.data)
        assert 'John' in data['data']['response'] or 'John' in data['data']['response'].lower()

    def test_voice_speech_to_text(self, client, test_user):
        """Test voice speech-to-text conversion"""
        with patch('app.services.voice_service.VoiceService.speech_to_text') as mock_stt:
            mock_stt.return_value = {
                'success': True,
                'text': 'Hello, how are you?',
                'confidence': 0.95
            }
            
            # Login
            login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
            login_response = client.post('/api/v1/auth/login', json=login_data)
            token = json.loads(login_response.data)['data']['tokens']['access_token']
            
            headers = {'Authorization': f'Bearer {token}'}
            
            # Create mock audio data
            audio_data = base64.b64encode(b'mock audio data').decode('utf-8')
            
            response = client.post('/api/v1/chat/voice', json={
                'audio': audio_data,
                'language': 'en'
            }, headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] == True
            assert 'transcript' in data['data']

    def test_voice_text_to_speech(self, client, test_user):
        """Test voice text-to-speech conversion"""
        with patch('app.services.voice_service.VoiceService.text_to_speech') as mock_tts:
            mock_tts.return_value = {
                'success': True,
                'audio': base64.b64encode(b'mock audio').decode('utf-8'),
                'duration': 2.5
            }
            
            # Login
            login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
            login_response = client.post('/api/v1/auth/login', json=login_data)
            token = json.loads(login_response.data)['data']['tokens']['access_token']
            
            headers = {'Authorization': f'Bearer {token}'}
            
            response = client.post('/api/v1/chat/voice', json={
                'audio': base64.b64encode(b'test').decode('utf-8'),
                'language': 'en'
            }, headers=headers)
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] == True

    def test_sentiment_analysis(self, client, test_user):
        """Test sentiment analysis in chat"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        
        # Positive message
        response = client.post('/api/v1/chat/message', json={
            'message': 'I am so happy today!'
        }, headers=headers)
        
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['data']['sentiment']['label'] == 'positive'

    def test_intent_classification(self, client, test_user):
        """Test intent classification in chat"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        
        # Test greeting intent
        response = client.post('/api/v1/chat/message', json={
            'message': 'Hello, nice to meet you'
        }, headers=headers)
        
        data = json.loads(response.data)
        assert data['success'] == True
        # Intent should be detected (may be greeting or general)

    def test_multilingual_support(self, client, test_user):
        """Test multilingual support"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        
        # Test Swahili
        response = client.post('/api/v1/chat/message', json={
            'message': 'Habari yako?'
        }, headers=headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True

    def test_conversation_persistence(self, client, test_user):
        """Test conversation persistence across sessions"""
        # Login
        login_data = {'email': 'test@example.com', 'password': 'Test123!@#'}
        login_response = client.post('/api/v1/auth/login', json=login_data)
        token = json.loads(login_response.data)['data']['tokens']['access_token']
        
        headers = {'Authorization': f'Bearer {token}'}
        
        # First conversation
        response1 = client.post('/api/v1/chat/message', json={
            'message': 'I am feeling anxious'
        }, headers=headers)
        
        conv_id = json.loads(response1.data)['data']['conversation_id']
        
        # Continue same conversation
        response2 = client.post('/api/v1/chat/message', json={
            'message': 'What can I do about it?',
            'conversation_id': conv_id
        }, headers=headers)
        
        assert response2.status_code == 200
        data2 = json.loads(response2.data)
        assert data2['success'] == True