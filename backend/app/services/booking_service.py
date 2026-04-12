"""
Booking Service - Volunteer session management
"""
from datetime import datetime, timedelta
from sqlalchemy import and_, or_
from flask import current_app

from app.extensions import db
from app.models.booking import Booking
from app.models.volunteer import Volunteer
from app.models.user import User
from app.models.notification import Notification
from app.utils.logger import get_logger
from app.constants.booking_status import BookingStatus
from app.services.notification_service import NotificationService

logger = get_logger(__name__)

class BookingService:
    """Service for booking operations"""

    def __init__(self):
        self.notification_service = NotificationService()

    def create_booking(self, user_id: int, volunteer_id: int, scheduled_start: datetime,
                       duration_minutes: int = 30, session_type: str = 'initial',
                       session_mode: str = 'voice', topics: list = None) -> dict:
        """Create a new booking"""
        try:
            # Validate volunteer availability
            volunteer = Volunteer.query.get(volunteer_id)
            if not volunteer:
                return {'success': False, 'error': 'VOLUNTEER_NOT_FOUND', 'message': 'Volunteer not found'}

            if not volunteer.is_online:
                return {'success': False, 'error': 'VOLUNTEER_OFFLINE', 'message': 'Volunteer is offline'}

            # Check if time slot is available
            scheduled_end = scheduled_start + timedelta(minutes=duration_minutes)

            conflicting = Booking.query.filter(
                Booking.volunteer_id == volunteer_id,
                Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED]),
                or_(
                    and_(Booking.scheduled_start <= scheduled_start, Booking.scheduled_end > scheduled_start),
                    and_(Booking.scheduled_start < scheduled_end, Booking.scheduled_end >= scheduled_end),
                    and_(Booking.scheduled_start >= scheduled_start, Booking.scheduled_end <= scheduled_end)
                )
            ).first()

            if conflicting:
                return {'success': False, 'error': 'SLOT_UNAVAILABLE', 'message': 'Time slot is already booked'}

            # Create booking
            booking = Booking(
                user_id=user_id,
                volunteer_id=volunteer_id,
                scheduled_start=scheduled_start,
                scheduled_end=scheduled_end,
                duration_minutes=duration_minutes,
                session_type=session_type,
                session_mode=session_mode,
                topics=topics or [],
                status=BookingStatus.PENDING
            )

            db.session.add(booking)
            db.session.commit()

            # Notify volunteer
            self.notification_service.send_booking_notification(
                volunteer.user_id,
                'booking_request',
                f"New booking request from user for {scheduled_start.strftime('%Y-%m-%d %H:%M')}"
            )

            logger.info(f"Booking created: {booking.booking_reference}")

            return {
                'success': True,
                'booking': booking.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Booking creation error: {str(e)}")
            return {'success': False, 'error': 'CREATE_FAILED', 'message': 'Failed to create booking'}

    def confirm_booking(self, booking_id: int, volunteer_id: int) -> dict:
        """Confirm a booking by volunteer"""
        try:
            booking = Booking.query.get(booking_id)

            if not booking:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Booking not found'}

            if booking.volunteer_id != volunteer_id:
                return {'success': False, 'error': 'UNAUTHORIZED', 'message': 'Not your booking'}

            if booking.status != BookingStatus.PENDING:
                return {'success': False, 'error': 'INVALID_STATUS', 'message': f'Cannot confirm {booking.status} booking'}

            booking.confirm()

            # Notify user
            self.notification_service.send_booking_notification(
                booking.user_id,
                'booking_confirmed',
                f"Your booking for {booking.scheduled_start.strftime('%Y-%m-%d %H:%M')} has been confirmed"
            )

            return {
                'success': True,
                'booking': booking.to_dict()
            }

        except Exception as e:
            logger.error(f"Booking confirmation error: {str(e)}")
            return {'success': False, 'error': 'CONFIRM_FAILED', 'message': 'Failed to confirm booking'}

    def cancel_booking(self, booking_id: int, user_id: int, reason: str = None) -> dict:
        """Cancel a booking"""
        try:
            booking = Booking.query.get(booking_id)

            if not booking:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Booking not found'}

            if booking.user_id != user_id and booking.volunteer_id != user_id:
                return {'success': False, 'error': 'UNAUTHORIZED', 'message': 'Not authorized to cancel'}

            if booking.status in [BookingStatus.COMPLETED, BookingStatus.CANCELLED]:
                return {'success': False, 'error': 'INVALID_STATUS', 'message': f'Cannot cancel {booking.status} booking'}

            booking.cancel(reason)

            # Notify the other party
            if user_id == booking.user_id:
                # User cancelled, notify volunteer
                self.notification_service.send_booking_notification(
                    booking.volunteer_id,
                    'booking_cancelled',
                    f"Booking for {booking.scheduled_start.strftime('%Y-%m-%d %H:%M')} was cancelled by user"
                )
            else:
                # Volunteer cancelled, notify user
                self.notification_service.send_booking_notification(
                    booking.user_id,
                    'booking_cancelled',
                    f"Your booking for {booking.scheduled_start.strftime('%Y-%m-%d %H:%M')} was cancelled by volunteer"
                )

            return {
                'success': True,
                'message': 'Booking cancelled'
            }

        except Exception as e:
            logger.error(f"Booking cancellation error: {str(e)}")
            return {'success': False, 'error': 'CANCEL_FAILED', 'message': 'Failed to cancel booking'}

    def reschedule_booking(self, booking_id: int, user_id: int,
                           new_start: datetime, new_duration: int = None) -> dict:
        """Reschedule a booking"""
        try:
            booking = Booking.query.get(booking_id)

            if not booking:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Booking not found'}

            if booking.user_id != user_id and booking.volunteer_id != user_id:
                return {'success': False, 'error': 'UNAUTHORIZED', 'message': 'Not authorized'}

            if booking.status in [BookingStatus.COMPLETED, BookingStatus.CANCELLED]:
                return {'success': False, 'error': 'INVALID_STATUS', 'message': f'Cannot reschedule {booking.status} booking'}

            duration = new_duration or booking.duration_minutes
            new_end = new_start + timedelta(minutes=duration)

            # Check availability
            conflicting = Booking.query.filter(
                Booking.volunteer_id == booking.volunteer_id,
                Booking.booking_id != booking_id,
                Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED]),
                or_(
                    and_(Booking.scheduled_start <= new_start, Booking.scheduled_end > new_start),
                    and_(Booking.scheduled_start < new_end, Booking.scheduled_end >= new_end),
                    and_(Booking.scheduled_start >= new_start, Booking.scheduled_end <= new_end)
                )
            ).first()

            if conflicting:
                return {'success': False, 'error': 'SLOT_UNAVAILABLE', 'message': 'New time slot is not available'}

            booking.reschedule(new_start, new_end)

            # Notify other party
            if user_id == booking.user_id:
                self.notification_service.send_booking_notification(
                    booking.volunteer_id,
                    'booking_rescheduled',
                    f"Booking rescheduled to {new_start.strftime('%Y-%m-%d %H:%M')}"
                )
            else:
                self.notification_service.send_booking_notification(
                    booking.user_id,
                    'booking_rescheduled',
                    f"Your booking has been rescheduled to {new_start.strftime('%Y-%m-%d %H:%M')}"
                )

            return {
                'success': True,
                'booking': booking.to_dict()
            }

        except Exception as e:
            logger.error(f"Booking reschedule error: {str(e)}")
            return {'success': False, 'error': 'RESCHEDULE_FAILED', 'message': 'Failed to reschedule'}

    def get_user_bookings(self, user_id: int, status: str = None,
                          page: int = 1, per_page: int = 20) -> dict:
        """Get bookings for a user"""
        query = Booking.query.filter_by(user_id=user_id)

        if status:
            query = query.filter_by(status=status)

        paginated = query.order_by(Booking.scheduled_start).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'bookings': [b.to_dict() for b in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_volunteer_bookings(self, volunteer_id: int, status: str = None,
                               page: int = 1, per_page: int = 20) -> dict:
        """Get bookings for a volunteer"""
        query = Booking.query.filter_by(volunteer_id=volunteer_id)

        if status:
            query = query.filter_by(status=status)

        paginated = query.order_by(Booking.scheduled_start).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'bookings': [b.to_dict() for b in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_available_slots(self, volunteer_id: int, date: datetime, duration: int = 30) -> list:
        """Get available time slots for a volunteer on a given date"""
        volunteer = Volunteer.query.get(volunteer_id)

        if not volunteer:
            return []

        # Get volunteer's availability for that day
        day_name = date.strftime('%A').lower()
        availability = volunteer.availability.get(day_name, [])

        if not availability:
            return []

        # Get existing bookings for that day
        day_start = datetime(date.year, date.month, date.day, 0, 0)
        day_end = day_start + timedelta(days=1)

        bookings = Booking.query.filter(
            Booking.volunteer_id == volunteer_id,
            Booking.scheduled_start >= day_start,
            Booking.scheduled_end <= day_end,
            Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED])
        ).all()

        # Generate available slots
        available_slots = []
        time_step = timedelta(minutes=duration)

        for slot in availability:
            start_time = datetime.strptime(slot['start'], '%H:%M')
            end_time = datetime.strptime(slot['end'], '%H:%M')

            current = start_time
            while current + time_step <= end_time:
                slot_start = day_start.replace(hour=current.hour, minute=current.minute)
                slot_end = slot_start + time_step

                # Check if slot conflicts with existing bookings
                is_available = True
                for booking in bookings:
                    if not (slot_end <= booking.scheduled_start or slot_start >= booking.scheduled_end):
                        is_available = False
                        break

                if is_available:
                    available_slots.append({
                        'start': slot_start.isoformat(),
                        'end': slot_end.isoformat()
                    })

                current += time_step

        return available_slots