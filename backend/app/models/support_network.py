"""
Support Network model for professional support (therapists, doctors, etc.)
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class SupportNetwork(db.Model):
    """Support network for professional healthcare providers"""
    __tablename__ = 'support_network'
    
    network_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    
    # Professional details
    provider_type = db.Column(db.String(50))  # therapist, psychiatrist, doctor, counselor
    provider_name = db.Column(db.String(200))
    provider_organization = db.Column(db.String(200))
    
    # Contact info
    phone = db.Column(db.String(20))
    email = db.Column(db.String(255))
    website = db.Column(db.String(500))
    address = db.Column(db.Text)
    
    # Appointment info
    last_appointment = db.Column(db.DateTime)
    next_appointment = db.Column(db.DateTime)
    appointment_frequency = db.Column(db.String(50))  # weekly, biweekly, monthly, as_needed
    
    # Notes
    notes = db.Column(db.Text)
    treatment_plan = db.Column(JSONB, default={})
    
    # Consent
    consent_to_share = db.Column(db.Boolean, default=False)
    consent_to_contact = db.Column(db.Boolean, default=False)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_primary = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.Index('idx_network_user', 'user_id', 'is_active'),
        db.Index('idx_network_type', 'provider_type'),
    )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'network_id': self.network_id,
            'provider_type': self.provider_type,
            'provider_name': self.provider_name,
            'provider_organization': self.provider_organization,
            'phone': self.phone,
            'email': self.email,
            'website': self.website,
            'address': self.address,
            'last_appointment': self.last_appointment.isoformat() if self.last_appointment else None,
            'next_appointment': self.next_appointment.isoformat() if self.next_appointment else None,
            'is_primary': self.is_primary,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<SupportNetwork User:{self.user_id} Provider:{self.provider_name}>'