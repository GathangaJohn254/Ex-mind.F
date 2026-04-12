"""
Voice Service - Speech-to-text and text-to-speech
"""
import io
import os
import base64
from typing import Dict, Any
from google.cloud import speech, texttospeech
from flask import current_app

from app.utils.logger import get_logger

logger = get_logger(__name__)

class VoiceService:
    """Service for voice processing"""

    def __init__(self):
        self.speech_client = None
        self.tts_client = None
        self.language_codes = {
            'en': 'en-US',
            'en-UK': 'en-GB',
            'sw': 'sw-KE',
            'sw-TZ': 'sw-TZ'
        }
        self.voice_names = {
            'en': {
                'male': 'en-US-Neural2-B',
                'female': 'en-US-Neural2-C',
                'neutral': 'en-US-Neural2-A'
            },
            'sw': {
                'male': 'sw-KE-Standard-A',
                'female': 'sw-KE-Standard-B',
                'neutral': 'sw-KE-Standard-C'
            }
        }
        self._init_clients()

    def _init_clients(self):
        """Initialize Google Cloud clients"""
        try:
            credentials_path = current_app.config.get('GOOGLE_APPLICATION_CREDENTIALS')
            if credentials_path and os.path.exists(credentials_path):
                self.speech_client = speech.SpeechClient()
                self.tts_client = texttospeech.TextToSpeechClient()
                logger.info("Voice service initialized")
            else:
                logger.warning("Google Cloud credentials not found. Voice service disabled.")
        except Exception as e:
            logger.error(f"Voice service initialization error: {str(e)}")

    def speech_to_text(self, audio_data: bytes, language: str = 'en',
                       sample_rate: int = 16000) -> Dict[str, Any]:
        """
        Convert speech to text
        Returns: {'success': bool, 'text': str, 'confidence': float}
        """
        if not self.speech_client:
            return {'success': False, 'error': 'SERVICE_UNAVAILABLE', 'message': 'Voice service not available'}

        try:
            language_code = self.language_codes.get(language, 'en-US')

            # Configure recognition
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                sample_rate_hertz=sample_rate,
                language_code=language_code,
                enable_automatic_punctuation=True,
                enable_word_confidence=True
            )

            audio = speech.RecognitionAudio(content=audio_data)

            # Perform recognition
            response = self.speech_client.recognize(config=config, audio=audio)

            if not response.results:
                return {'success': False, 'error': 'NO_SPEECH', 'message': 'No speech detected'}

            # Get best result
            result = response.results[0]
            alternative = result.alternatives[0]

            return {
                'success': True,
                'text': alternative.transcript,
                'confidence': alternative.confidence,
                'language': language,
                'is_final': result.is_final
            }

        except Exception as e:
            logger.error(f"Speech-to-text error: {str(e)}")
            return {'success': False, 'error': 'STT_FAILED', 'message': 'Failed to convert speech to text'}

    def text_to_speech(self, text: str, language: str = 'en',
                       gender: str = 'neutral', speed: float = 1.0,
                       pitch: float = 0.0) -> Dict[str, Any]:
        """
        Convert text to speech
        Returns: {'success': bool, 'audio': base64_string, 'duration': float}
        """
        if not self.tts_client:
            return {'success': False, 'error': 'SERVICE_UNAVAILABLE', 'message': 'Voice service not available'}

        try:
            # Get voice configuration
            voice_lang = self.language_codes.get(language, 'en-US')
            voice_name = self.voice_names.get(language, self.voice_names['en']).get(gender, self.voice_names['en']['neutral'])

            # Configure synthesis
            synthesis_input = texttospeech.SynthesisInput(text=text)

            voice = texttospeech.VoiceSelectionParams(
                language_code=voice_lang,
                name=voice_name
            )

            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=speed,
                pitch=pitch
            )

            # Perform synthesis
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )

            # Convert to base64 for transmission
            audio_b64 = base64.b64encode(response.audio_content).decode('utf-8')

            # Estimate duration (rough estimate: ~150 words per minute)
            word_count = len(text.split())
            duration_seconds = (word_count / 150) * 60 / speed

            return {
                'success': True,
                'audio': audio_b64,
                'duration': duration_seconds,
                'format': 'mp3',
                'text_length': len(text),
                'voice': voice_name
            }

        except Exception as e:
            logger.error(f"Text-to-speech error: {str(e)}")
            return {'success': False, 'error': 'TTS_FAILED', 'message': 'Failed to convert text to speech'}

    def transcribe_streaming(self, audio_stream, language: str = 'en') -> Dict[str, Any]:
        """
        Streaming speech-to-text for real-time transcription
        """
        if not self.speech_client:
            return {'success': False, 'error': 'SERVICE_UNAVAILABLE', 'message': 'Voice service not available'}

        try:
            language_code = self.language_codes.get(language, 'en-US')

            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                sample_rate_hertz=16000,
                language_code=language_code,
                enable_automatic_punctuation=True,
                enable_word_confidence=True
            )

            streaming_config = speech.StreamingRecognitionConfig(
                config=config,
                interim_results=True
            )

            # Generator for audio chunks
            def audio_generator():
                for chunk in audio_stream:
                    yield speech.StreamingRecognizeRequest(audio_content=chunk)

            responses = self.speech_client.streaming_recognize(
                config=streaming_config,
                requests=audio_generator()
            )

            results = []
            for response in responses:
                for result in response.results:
                    alternative = result.alternatives[0]
                    results.append({
                        'text': alternative.transcript,
                        'confidence': alternative.confidence,
                        'is_final': result.is_final
                    })

            return {
                'success': True,
                'results': results
            }

        except Exception as e:
            logger.error(f"Streaming STT error: {str(e)}")
            return {'success': False, 'error': 'STREAM_FAILED', 'message': 'Failed to process streaming audio'}

    def get_available_voices(self) -> Dict[str, Any]:
        """Get available voices for the application"""
        if not self.tts_client:
            return {'success': False, 'error': 'SERVICE_UNAVAILABLE'}

        try:
            voices = {}
            for lang in ['en', 'sw']:
                lang_code = self.language_codes.get(lang, 'en-US')
                response = self.tts_client.list_voices(language_code=lang_code)

                voices[lang] = []
                for voice in response.voices:
                    voices[lang].append({
                        'name': voice.name,
                        'gender': voice.ssml_gender.name,
                        'language_codes': voice.language_codes
                    })

            return {
                'success': True,
                'voices': voices
            }

        except Exception as e:
            logger.error(f"List voices error: {str(e)}")
            return {'success': False, 'error': 'LIST_FAILED', 'message': 'Failed to list voices'}

    def detect_emotion_from_voice(self, audio_data: bytes) -> Dict[str, Any]:
        """
        Detect emotion from voice (simplified - would use advanced models in production)
        """
        # Convert speech to text first
        stt_result = self.speech_to_text(audio_data)

        if not stt_result['success']:
            return {'success': False, 'error': stt_result.get('error')}

        # Analyze text for sentiment (as proxy for emotion)
        from app.services.sentiment_service import SentimentService
        sentiment_service = SentimentService()

        sentiment = sentiment_service.analyze(stt_result['text'])

        return {
            'success': True,
            'text': stt_result['text'],
            'emotion': sentiment['emotions'][0] if sentiment['emotions'] else 'neutral',
            'confidence': stt_result['confidence'],
            'sentiment': sentiment
        }