"""
Donation routes
"""
from flask import Blueprint, request, jsonify
from app.controllers.donation_controller import DonationController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('donations', __name__)
controller = DonationController()

@bp.route('/', methods=['GET'])
@AuthMiddleware.jwt_required
def get_donations():
    """Get user's donations"""
    return controller.get_donations()

@bp.route('/<int:donation_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def get_donation(donation_id):
    """Get specific donation"""
    return controller.get_donation(donation_id)

@bp.route('/', methods=['POST'])
@AuthMiddleware.jwt_required
def create_donation():
    """Create a new donation"""
    return controller.create_donation()

@bp.route('/<int:donation_id>/receipt', methods=['GET'])
@AuthMiddleware.jwt_required
def get_receipt(donation_id):
    """Get donation receipt"""
    return controller.get_receipt(donation_id)

@bp.route('/stats', methods=['GET'])
def get_stats():
    """Get donation statistics"""
    return controller.get_stats()

@bp.route('/export', methods=['GET'])
@AuthMiddleware.jwt_required
def export_donations():
    """Export donations data"""
    return controller.export_donations()

@bp.route('/leaderboard', methods=['GET'])
def get_leaderboard():
    """Get donation leaderboard"""
    return controller.get_leaderboard()