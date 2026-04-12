"""
Booking routes
"""
from flask import Blueprint
from app.controllers.booking_controller import BookingController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('bookings', __name__)
controller = BookingController()

@bp.route('/', methods=['POST'])
@AuthMiddleware.jwt_required
def create_booking():
    """Create a new booking"""
    return controller.create_booking()

@bp.route('/<int:booking_id>/confirm', methods=['POST'])
@AuthMiddleware.jwt_required
def confirm_booking(booking_id):
    """Confirm a booking (volunteer only)"""
    return controller.confirm_booking(booking_id)

@bp.route('/<int:booking_id>/cancel', methods=['POST'])
@AuthMiddleware.jwt_required
def cancel_booking(booking_id):
    """Cancel a booking"""
    return controller.cancel_booking(booking_id)

@bp.route('/<int:booking_id>/reschedule', methods=['POST'])
@AuthMiddleware.jwt_required
def reschedule_booking(booking_id):
    """Reschedule a booking"""
    return controller.reschedule_booking(booking_id)

@bp.route('/user', methods=['GET'])
@AuthMiddleware.jwt_required
def get_user_bookings():
    """Get user's bookings"""
    return controller.get_user_bookings()

@bp.route('/volunteer', methods=['GET'])
@AuthMiddleware.jwt_required
def get_volunteer_bookings():
    """Get volunteer's bookings"""
    return controller.get_volunteer_bookings()

@bp.route('/available-slots/<int:volunteer_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def get_available_slots(volunteer_id):
    """Get available time slots for a volunteer"""
    return controller.get_available_slots(volunteer_id)