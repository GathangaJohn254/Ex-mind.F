"""
Volunteer Service - Volunteer management
"""
from datetime import datetime, timedelta
from sqlalchemy import desc, func

from app.extensions import db
from app.models.volunteer import Volunteer
from app.models.user import User
from app.models.booking import Booking
from app.models.crisis_alert import CrisisAlert
from app.utils.logger import get_logger
from app.constants.booking_status import BookingStatus

logger = get_logger(__name__)

class VolunteerService:
    """Service for volunteer operations"""

    def get_volunteer_profile(self, user_id: int) -> dict:
        """Get volunteer profile"""
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()

        if not volunteer:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

        return {
            'success': True,
            'volunteer': volunteer.to_dict()
        }

    def update_availability(self, user_id: int, availability: dict) -> dict:
        """Update volunteer availability"""
        try:
            volunteer = Volunteer.query.filter_by(user_id=user_id).first()

            if not volunteer:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

            volunteer.availability = availability
            db.session.commit()

            return {
                'success': True,
                'message': 'Availability updated',
                'availability': volunteer.availability
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Availability update error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to update availability'}

    def update_status(self, user_id: int, is_online: bool) -> dict:
        """Update volunteer online status"""
        try:
            volunteer = Volunteer.query.filter_by(user_id=user_id).first()

            if not volunteer:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

            if is_online:
                volunteer.go_online()
            else:
                volunteer.go_offline()

            return {
                'success': True,
                'message': f"Status updated to {'online' if is_online else 'offline'}",
                'is_online': volunteer.is_online
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Status update error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to update status'}

    def get_dashboard(self, user_id: int) -> dict:
        """Get volunteer dashboard data"""
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()

        if not volunteer:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

        # Get pending crisis alerts
        pending_alerts = CrisisAlert.query.filter(
            CrisisAlert.escalated == True,
            CrisisAlert.resolved == False,
            CrisisAlert.volunteer_id == volunteer.volunteer_id
        ).order_by(desc(CrisisAlert.risk_score)).limit(10).all()

        # Get today's bookings
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)

        today_bookings = Booking.query.filter(
            Booking.volunteer_id == volunteer.volunteer_id,
            Booking.scheduled_start.between(today_start, today_end),
            Booking.status == BookingStatus.CONFIRMED
        ).order_by(Booking.scheduled_start).all()

        # Get upcoming bookings
        upcoming_bookings = Booking.query.filter(
            Booking.volunteer_id == volunteer.volunteer_id,
            Booking.scheduled_start > datetime.utcnow(),
            Booking.status == BookingStatus.CONFIRMED
        ).order_by(Booking.scheduled_start).limit(20).all()

        # Get recent completed sessions
        recent_sessions = Booking.query.filter(
            Booking.volunteer_id == volunteer.volunteer_id,
            Booking.status == BookingStatus.COMPLETED
        ).order_by(desc(Booking.completed_at)).limit(10).all()

        return {
            'success': True,
            'volunteer': volunteer.to_dict(),
            'pending_crises': [c.to_dict() for c in pending_alerts],
            'today_bookings': [b.to_dict() for b in today_bookings],
            'upcoming_bookings': [b.to_dict() for b in upcoming_bookings],
            'recent_sessions': [b.to_dict() for b in recent_sessions],
            'stats': {
                'total_sessions': volunteer.total_sessions,
                'crisis_handled': volunteer.total_crisis_handled,
                'avg_rating': volunteer.avg_rating,
                'current_load': volunteer.current_load
            }
        }

    def get_volunteer_sessions(self, user_id: int, status: str = None,
                               page: int = 1, per_page: int = 20) -> dict:
        """Get volunteer's sessions"""
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()

        if not volunteer:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

        query = Booking.query.filter_by(volunteer_id=volunteer.volunteer_id)

        if status:
            query = query.filter_by(status=status)

        paginated = query.order_by(desc(Booking.scheduled_start)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'success': True,
            'sessions': [b.to_dict() for b in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_session_details(self, user_id: int, session_id: int) -> dict:
        """Get detailed session information"""
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()

        if not volunteer:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

        session = Booking.query.filter_by(
            booking_id=session_id,
            volunteer_id=volunteer.volunteer_id
        ).first()

        if not session:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Session not found'}

        # Get user details
        user = User.query.get(session.user_id)

        # Get related crisis alerts
        alerts = CrisisAlert.query.filter_by(
            user_id=session.user_id,
            resolved=True
        ).order_by(desc(CrisisAlert.detected_at)).limit(5).all()

        return {
            'success': True,
            'session': session.to_dict(),
            'user': user.to_public_dict() if user else None,
            'previous_alerts': [a.to_dict() for a in alerts],
            'notes': {
                'user_notes': session.user_notes,
                'volunteer_notes': session.volunteer_notes,
                'private_notes': session.private_notes
            }
        }

    def add_session_notes(self, user_id: int, session_id: int,
                          notes: str, is_private: bool = False) -> dict:
        """Add notes to session"""
        try:
            volunteer = Volunteer.query.filter_by(user_id=user_id).first()

            if not volunteer:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

            session = Booking.query.filter_by(
                booking_id=session_id,
                volunteer_id=volunteer.volunteer_id
            ).first()

            if not session:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Session not found'}

            if is_private:
                session.private_notes = notes
            else:
                session.volunteer_notes = notes

            db.session.commit()

            return {
                'success': True,
                'message': 'Notes added successfully'
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Add notes error: {str(e)}")
            return {'success': False, 'error': 'UPDATE_FAILED', 'message': 'Failed to add notes'}

    def complete_session(self, user_id: int, session_id: int,
                         rating: int = None, feedback: str = None) -> dict:
        """Mark session as completed"""
        try:
            volunteer = Volunteer.query.filter_by(user_id=user_id).first()

            if not volunteer:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

            session = Booking.query.filter_by(
                booking_id=session_id,
                volunteer_id=volunteer.volunteer_id
            ).first()

            if not session:
                return {'success': False, 'error': 'NOT_FOUND', 'message': 'Session not found'}

            session.complete()

            if rating:
                session.volunteer_rating = rating
                session.volunteer_feedback = feedback
                volunteer.add_rating(rating)

            volunteer.record_session(crisis=session.session_type == 'crisis')

            return {
                'success': True,
                'message': 'Session marked as completed'
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Complete session error: {str(e)}")
            return {'success': False, 'error': 'COMPLETE_FAILED', 'message': 'Failed to complete session'}

    def get_volunteer_stats(self, user_id: int, period: str = 'week') -> dict:
        """Get volunteer statistics"""
        volunteer = Volunteer.query.filter_by(user_id=user_id).first()

        if not volunteer:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Volunteer not found'}

        now = datetime.utcnow()
        if period == 'week':
            start_date = now - timedelta(days=7)
        elif period == 'month':
            start_date = now - timedelta(days=30)
        elif period == 'year':
            start_date = now - timedelta(days=365)
        else:
            start_date = None

        # Sessions in period
        session_query = Booking.query.filter_by(volunteer_id=volunteer.volunteer_id)
        if start_date:
            session_query = session_query.filter(Booking.created_at >= start_date)

        sessions_in_period = session_query.count()
        completed_in_period = session_query.filter_by(status=BookingStatus.COMPLETED).count()

        # Crisis handled in period
        crisis_query = CrisisAlert.query.filter_by(volunteer_id=volunteer.volunteer_id, resolved=True)
        if start_date:
            crisis_query = crisis_query.filter(CrisisAlert.resolved_at >= start_date)

        crises_handled = crisis_query.count()

        # Average response time
        response_times = CrisisAlert.query.filter(
            CrisisAlert.volunteer_id == volunteer.volunteer_id,
            CrisisAlert.volunteer_response_time.isnot(None)
        ).all()
        avg_response = sum(r.volunteer_response_time for r in response_times) / len(response_times) if response_times else 0

        return {
            'success': True,
            'stats': {
                'period': period,
                'total_sessions': volunteer.total_sessions,
                'sessions_in_period': sessions_in_period,
                'completion_rate': (completed_in_period / sessions_in_period * 100) if sessions_in_period > 0 else 0,
                'crises_handled': volunteer.total_crisis_handled,
                'crises_in_period': crises_handled,
                'avg_response_time_seconds': round(avg_response, 1),
                'avg_rating': volunteer.avg_rating,
                'rating_count': volunteer.rating_count
            }
        }

    def get_available_volunteers(self, datetime: datetime, duration: int = 30) -> list:
        """Get available volunteers for a specific time slot"""
        start_time = datetime
        end_time = start_time + timedelta(minutes=duration)

        # Get all active volunteers
        volunteers = Volunteer.query.filter_by(status='active', is_online=True).all()

        available = []
        for volunteer in volunteers:
            # Check if available at that time
            if volunteer.is_available_at(start_time):
                # Check if not already booked
                conflict = Booking.query.filter(
                    Booking.volunteer_id == volunteer.volunteer_id,
                    Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED]),
                    Booking.scheduled_start < end_time,
                    Booking.scheduled_end > start_time
                ).first()

                if not conflict:
                    available.append(volunteer)

        return [v.to_dict() for v in available]