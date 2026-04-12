"""
Chat Schemas - Validation for chat requests
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class ChatMessageSchema(Schema):
    """Chat message request schema"""
    message = fields.Str(required=True, validate=validate.Length(min=1, max=5000))
    conversation_id = fields.Int()
    session_id = fields.Str()
    
    @validates_schema
    def validate_conversation_identifier(self, data, **kwargs):
        """Validate either conversation_id or session_id is provided"""
        if not data.get('conversation_id') and not data.get('session_id'):
            raise ValidationError('Either conversation_id or session_id is required')

class ChatResponseSchema(Schema):
    """Chat response schema"""
    success = fields.Bool()
    response = fields.Str()
    sentiment = fields.Dict()
    crisis_detected = fields.Bool()
    conversation_id = fields.Int()
    session_id = fields.Str()
    timestamp = fields.DateTime()

class ConversationSchema(Schema):
    """Conversation schema"""
    conv_id = fields.Int()
    session_id = fields.Str()
    conversation_type = fields.Str()
    status = fields.Str()
    message_count = fields.Int()
    average_sentiment = fields.Float()
    escalated = fields.Bool()
    started_at = fields.DateTime()
    ended_at = fields.DateTime()
    messages = fields.List(fields.Dict())

class ConversationListSchema(Schema):
    """Conversation list schema"""
    conversations = fields.List(fields.Nested(ConversationSchema))
    pagination = fields.Dict()

class VoiceMessageSchema(Schema):
    """Voice message request schema"""
    audio = fields.Str(required=True)  # base64 encoded audio
    format = fields.Str(missing='webm', validate=validate.OneOf(['webm', 'mp3', 'wav']))
    language = fields.Str(missing='en', validate=validate.OneOf(['en', 'sw']))
    conversation_id = fields.Int()