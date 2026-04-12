"""
Test Booking Model
"""
import pytest
from datetime import datetime, timedelta
from app.models.booking import Booking
from app.constants.booking_status import BookingStatus

class TestBookingModel:
    """Test Booking Model"""

    def test_create_booking(self, db_session, test_user, test_volunteer):
        """Test creating a booking"""
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=test_volunteer.user_id).first()
        
        scheduled_start = datetime.utcnow() + timedelta(days=2)
        scheduled_end = scheduled_start + timedelta(minutes=30)
        
        booking = Booking(
            user_id=test_user.user_id,
            volunteer_id=volunteer.volunteer_id,
            scheduled_start=scheduled_start,
            scheduled_end=scheduled_end,
            session_type='initial',
            session_mode='voice'
        )
        db_session.add(booking)
        db_session.commit()
        
        assert booking.booking_id is not None
        assert booking.booking_reference is not None
        assert booking.status == BookingStatus.PENDING

    def test_generate_booking_reference(self, db_session, test_user, test_volunteer):
        """Test booking reference generation"""
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=test_volunteer.user_id).first()
        
        booking = Booking(
            user_id=test_user.user_id,
            volunteer_id=volunteer.volunteer_id,
            scheduled_start=datetime.utcnow() + timedelta(days=1),
            scheduled_end=datetime.utcnow() + timedelta(days=1, minutes=30)
        )
        booking.generate_booking_reference()
        
        assert booking.booking_reference is not None
        assert booking.booking_reference.startswith('BK')

    def test_confirm_booking(self, db_session, test_booking):
        """Test confirming a booking"""
        test_booking.confirm()
        
        assert test_booking.status == BookingStatus.CONFIRMED
        assert test_booking.confirmed_at is not None

    def test_cancel_booking(self, db_session, test_booking):
        """Test cancelling a booking"""
        test_booking.cancel('No longer needed')
        
        assert test_booking.status == BookingStatus.CANCELLED
        assert test_booking.cancellation_reason == 'No longer needed'
        assert test_booking.cancelled_at is not None

    def test_complete_booking(self, db_session, test_booking):
        """Test completing a booking"""
        test_booking.complete()
        
        assert test_booking.status == BookingStatus.COMPLETED
        assert test_booking.completed_at is not None

    def test_reschedule_booking(self, db_session, test_booking):
        """Test rescheduling a booking"""
        new_start = test_booking.scheduled_start + timedelta(days=1)
        new_end = new_start + timedelta(minutes=test_booking.duration_minutes)
        
        test_booking.reschedule(new_start, new_end)
        
        assert test_booking.status == BookingStatus.RESCHEDULED
        assert test_booking.reschedule_count == 1
        assert test_booking.scheduled_start == new_start