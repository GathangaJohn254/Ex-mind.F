"""
Chat routes
"""
from flask import Blueprint
from app.controllers.chat_controller import ChatController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('chat', __name__)
controller = ChatController()

@bp.route('/message', methods=['POST'])
@AuthMiddleware.jwt_required
def send_message():
    """Send a message to AI"""
    return controller.send_message()

@bp.route('/voice', methods=['POST'])
@AuthMiddleware.jwt_required
def voice_message():
    """Send voice message"""
    return controller.voice_message()

@bp.route('/conversations', methods=['GET'])
@AuthMiddleware.jwt_required
def get_conversations():
    """Get user's conversations"""
    return controller.get_conversations()

@bp.route('/conversations/<int:conversation_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def get_conversation(conversation_id):
    """Get a specific conversation"""
    return controller.get_conversation(conversation_id)

@bp.route('/conversations/<int:conversation_id>/end', methods=['POST'])
@AuthMiddleware.jwt_required
def end_conversation(conversation_id):
    """End a conversation"""
    return controller.end_conversation(conversation_id)