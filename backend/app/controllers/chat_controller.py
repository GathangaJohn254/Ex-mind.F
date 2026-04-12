"""
Chat Controller - Chat and conversation management
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.chat_service import ChatService
from app.utils.decorators import handle_exceptions, rate_limit
from app.constants.error_codes import ErrorCodes

class ChatController:
    """Chat controller for conversation management"""

    def __init__(self):
        self.service = ChatService()

    @jwt_required()
    @rate_limit(limit=100, period=60)
    @handle_exceptions
    def send_message(self):
        """Send a message to AI"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'message' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'message is required'
            }), 400
        
        result = self.service.send_message(
            user_id=user_id,
            message=data['message'],
            conversation_id=data.get('conversation_id')
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @handle_exceptions
    def get_conversations(self):
        """Get user's conversations"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        result = self.service.get_conversations(user_id, page, per_page)
        return jsonify(result), 200

    @jwt_required()
    @handle_exceptions
    def get_conversation(self, conversation_id):
        """Get a specific conversation"""
        user_id = get_jwt_identity()
        
        result = self.service.get_conversation(conversation_id, user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'data': result['conversation']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @jwt_required()
    @handle_exceptions
    def end_conversation(self, conversation_id):
        """End a conversation"""
        user_id = get_jwt_identity()
        
        result = self.service.end_conversation(conversation_id, user_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Conversation ended'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400

    @jwt_required()
    @rate_limit(limit=50, period=60)
    @handle_exceptions
    def voice_message(self):
        """Send voice message for transcription and response"""
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if 'audio' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'audio is required'
            }), 400
        
        import base64
        audio_bytes = base64.b64decode(data['audio'])
        
        from app.services.voice_service import VoiceService
        voice_service = VoiceService()
        
        # Transcribe audio
        transcription = voice_service.speech_to_text(
            audio_bytes,
            language=data.get('language', 'en')
        )
        
        if not transcription['success']:
            return jsonify({
                'success': False,
                'error': transcription.get('error'),
                'message': transcription.get('message')
            }), 400
        
        # Process the transcribed text
        result = self.service.send_message(
            user_id=user_id,
            message=transcription['text'],
            conversation_id=data.get('conversation_id')
        )
        
        if result['success']:
            # Convert response to speech
            tts_result = voice_service.text_to_speech(
                text=result['response'],
                language=data.get('language', 'en'),
                gender=data.get('voice_gender', 'neutral'),
                speed=data.get('speed', 1.0)
            )
            
            return jsonify({
                'success': True,
                'data': {
                    'transcript': transcription['text'],
                    'confidence': transcription['confidence'],
                    'response': result['response'],
                    'audio': tts_result.get('audio') if tts_result['success'] else None,
                    'conversation_id': result.get('conversation_id')
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 400