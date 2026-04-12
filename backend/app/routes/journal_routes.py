"""
Journal routes
"""
from flask import Blueprint
from app.controllers.journal_controller import JournalController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('journal', __name__)
controller = JournalController()

@bp.route('/', methods=['POST'])
@AuthMiddleware.jwt_required
def create_entry():
    """Create a journal entry"""
    return controller.create_entry()

@bp.route('/', methods=['GET'])
@AuthMiddleware.jwt_required
def get_entries():
    """Get user's journal entries"""
    return controller.get_entries()

@bp.route('/<int:entry_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def get_entry(entry_id):
    """Get specific journal entry"""
    return controller.get_entry(entry_id)

@bp.route('/<int:entry_id>', methods=['PUT'])
@AuthMiddleware.jwt_required
def update_entry(entry_id):
    """Update journal entry"""
    return controller.update_entry(entry_id)

@bp.route('/<int:entry_id>', methods=['DELETE'])
@AuthMiddleware.jwt_required
def delete_entry(entry_id):
    """Delete journal entry"""
    return controller.delete_entry(entry_id)

@bp.route('/<int:entry_id>/share', methods=['POST'])
@AuthMiddleware.jwt_required
def share_entry(entry_id):
    """Share journal entry with circle members"""
    return controller.share_entry(entry_id)