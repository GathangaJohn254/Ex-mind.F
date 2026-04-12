"""
Booking Repository - Booking-specific database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import func, desc, and_, or_
from app.repositories.base_repository import BaseRepository
from app.models.booking import Booking
from app.constants.booking_status import BookingStatus
from app.extensions import db

class BookingRepository(BaseRepository[Booking]):
    """Repository for Booking model"""

    def __init__(self):
        super().__init__(Booking)

    def get_user_bookings(self, user_id: int, status: str = None,
                          page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get bookings for a user"""
        query = Booking.query.filter_by(user_id=user_id)
        if status:
            query = query.filter_by(status=status)
        paginated = query.order_by(desc(Booking.scheduled_start)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_volunteer_bookings(self, volunteer_id: int, status: str = None,
                               page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get bookings for a volunteer"""
        query = Booking.query.filter_by(volunteer_id=volunteer_id)
        if status:
            query = query.filter_by(status=status)
        paginated = query.order_by(desc(Booking.scheduled_start)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_upcoming_bookings(self, user_id: int, limit: int = 10) -> List[Booking]:
        """Get upcoming bookings for a user"""
        return Booking.query.filter(
            Booking.user_id == user_id,
            Booking.scheduled_start > datetime.utcnow(),
            Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.PENDING])
        ).order_by(Booking.scheduled_start).limit(limit).all()

    def check_slot_availability(self, volunteer_id: int, start: datetime,
                                end: datetime, exclude_booking_id: int = None) -> bool:
        """Check if time slot is available"""
        query = Booking.query.filter(
            Booking.volunteer_id == volunteer_id,
            Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED]),
            or_(
                and_(Booking.scheduled_start <= start, Booking.scheduled_end > start),
                and_(Booking.scheduled_start < end, Booking.scheduled_end >= end),
                and_(Booking.scheduled_start >= start, Booking.scheduled_end <= end)
            )
        )
        if exclude_booking_id:
            query = query.filter(Booking.booking_id != exclude_booking_id)
        return query.first() is None

    def get_volunteer_schedule(self, volunteer_id: int, date: datetime) -> List[Booking]:
        """Get volunteer's bookings for a specific date"""
        start = datetime(date.year, date.month, date.day, 0, 0)
        end = start + timedelta(days=1)
        return Booking.query.filter(
            Booking.volunteer_id == volunteer_id,
            Booking.scheduled_start >= start,
            Booking.scheduled_end <= end,
            Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED])
        ).order_by(Booking.scheduled_start).all()

    def get_booking_stats(self, volunteer_id: int, days: int = 30) -> Dict[str, Any]:
        """Get booking statistics for a volunteer"""
        start_date = datetime.utcnow() - timedelta(days=days)
        bookings = Booking.query.filter(
            Booking.volunteer_id == volunteer_id,
            Booking.created_at >= start_date
        ).all()

        total = len(bookings)
        completed = sum(1 for b in bookings if b.status == BookingStatus.COMPLETED)
        cancelled = sum(1 for b in bookings if b.status == BookingStatus.CANCELLED)
        no_show = sum(1 for b in bookings if b.status == BookingStatus.NO_SHOW)

        return {
            'total': total,
            'completed': completed,
            'cancelled': cancelled,
            'no_show': no_show,
            'completion_rate': (completed / total * 100) if total > 0 else 0
        }

    def get_upcoming_reminders(self, hours: int = 24) -> List[Booking]:
        """Get bookings that need reminders"""
        now = datetime.utcnow()
        reminder_time = now + timedelta(hours=hours)
        return Booking.query.filter(
            Booking.scheduled_start.between(now, reminder_time),
            Booking.status == BookingStatus.CONFIRMED,
            Booking.reminder_sent == False
        ).all()