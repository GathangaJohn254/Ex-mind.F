"""
Booking model for volunteer sessions
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db
from app.constants.booking_status import BookingStatus

class Booking(db.Model):
    """Booking model for volunteer sessions"""
    __tablename__ = 'bookings'
    
    booking_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey('volunteers.volunteer_id'), nullable=False)
    
    # Booking details
    session_type = db.Column(db.String(50))  # initial, followup, crisis, therapy
    session_mode = db.Column(db.String(20))  # voice, video, chat
    duration = db.Column(db.Integer)  # in minutes
    scheduled_start = db.Column(db.DateTime, nullable=False)
    scheduled_end = db.Column(db.DateTime, nullable=False)
    
    # Status
    status = db.Column(db.String(20), default=BookingStatus.PENDING)
    cancellation_reason = db.Column(db.Text)
    reschedule_count = db.Column(db.Integer, default=0)
    
    # Topics/Notes
    topics = db.Column(JSONB, default=[])
    user_notes = db.Column(db.Text)
    volunteer_notes = db.Column(db.Text)
    private_notes = db.Column(db.Text)  # volunteer only
    
    # Meeting details
    meeting_link = db.Column(db.String(500))
    meeting_password = db.Column(db.String(100))
    
    # Reminders
    reminder_sent = db.Column(db.Boolean, default=False)
    reminder_sent_at = db.Column(db.DateTime)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    cancelled_at = db.Column(db.DateTime)
    
    # Feedback
    user_rating = db.Column(db.Integer)  # 1-5
    user_feedback = db.Column(db.Text)
    volunteer_rating = db.Column(db.Integer)
    volunteer_feedback = db.Column(db.Text)
    
    __table_args__ = (
        db.Index('idx_bookings_user', 'user_id', 'status'),
        db.Index('idx_bookings_volunteer', 'volunteer_id', 'scheduled_start'),
        db.Index('idx_bookings_schedule', 'scheduled_start', 'status'),
    )
    
    def confirm(self):
        """Confirm booking"""
        self.status = BookingStatus.CONFIRMED
        db.session.commit()
    
    def cancel(self, reason=None, cancelled_by='user'):
        """Cancel booking"""
        self.status = BookingStatus.CANCELLED
        self.cancellation_reason = reason
        self.cancelled_at = datetime.utcnow()
        db.session.commit()
    
    def complete(self):
        """Mark booking as completed"""
        self.status = BookingStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        db.session.commit()
    
    def reschedule(self, new_start, new_end):
        """Reschedule booking"""
        self.scheduled_start = new_start
        self.scheduled_end = new_end
        self.reschedule_count += 1
        self.status = BookingStatus.RESCHEDULED
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'booking_id': self.booking_id,
            'session_type': self.session_type,
            'session_mode': self.session_mode,
            'duration': self.duration,
            'scheduled_start': self.scheduled_start.isoformat(),
            'scheduled_end': self.scheduled_end.isoformat(),
            'status': self.status,
            'topics': self.topics,
            'meeting_link': self.meeting_link,
            'user_rating': self.user_rating,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Booking {self.booking_id}: User {self.user_id} with Volunteer {self.volunteer_id}>'