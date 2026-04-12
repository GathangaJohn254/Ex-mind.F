"""
Volunteer Repository - Volunteer database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import desc
from app.repositories.base_repository import BaseRepository
from app.models.volunteer import Volunteer
from app.extensions import db

class VolunteerRepository(BaseRepository[Volunteer]):
    """Repository for Volunteer model"""

    def __init__(self):
        super().__init__(Volunteer)

    def get_by_user_id(self, user_id: int) -> Optional[Volunteer]:
        """Get volunteer by user ID"""
        return self.get_by(user_id=user_id)

    def get_active_volunteers(self, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get active volunteers"""
        return self.get_paginated(page=page, per_page=per_page, status='active')

    def get_online_volunteers(self) -> List[Volunteer]:
        """Get volunteers currently online"""
        return self.get_all(is_online=True, status='active')

    def get_available_volunteers(self, datetime: datetime, duration: int = 30) -> List[Volunteer]:
        """Get volunteers available at a specific time"""
        from app.models.booking import Booking
        from app.constants.booking_status import BookingStatus
        from datetime import timedelta

        start = datetime
        end = start + timedelta(minutes=duration)
        day_name = start.strftime('%A').lower()

        volunteers = self.get_all(is_online=True, status='active')
        available = []

        for volunteer in volunteers:
            # Check availability for the day
            day_availability = volunteer.availability.get(day_name, [])
            time_str = start.strftime('%H:%M')

            is_available = False
            for slot in day_availability:
                if slot.get('start') <= time_str <= slot.get('end'):
                    is_available = True
                    break

            if not is_available:
                continue

            # Check for conflicting bookings
            conflict = Booking.query.filter(
                Booking.volunteer_id == volunteer.volunteer_id,
                Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED]),
                Booking.scheduled_start < end,
                Booking.scheduled_end > start
            ).first()

            if not conflict:
                available.append(volunteer)

        return available

    def get_volunteer_stats(self, volunteer_id: int) -> Dict[str, Any]:
        """Get volunteer statistics"""
        volunteer = self.get(volunteer_id)
        if not volunteer:
            return {}

        return {
            'total_sessions': volunteer.total_sessions,
            'crisis_handled': volunteer.total_crisis_handled,
            'avg_response_time': volunteer.avg_response_time,
            'avg_rating': volunteer.avg_rating,
            'rating_count': volunteer.rating_count,
            'current_load': volunteer.current_load,
            'max_concurrent': volunteer.max_concurrent,
            'is_online': volunteer.is_online
        }

    def update_response_time(self, volunteer_id: int, response_time: int) -> None:
        """Update volunteer's average response time"""
        volunteer = self.get(volunteer_id)
        if volunteer:
            total = volunteer.avg_response_time * volunteer.total_crisis_handled + response_time
            volunteer.total_crisis_handled += 1
            volunteer.avg_response_time = total / volunteer.total_crisis_handled
            db.session.commit()