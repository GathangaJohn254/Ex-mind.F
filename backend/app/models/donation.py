"""
Donation model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db
from app.constants.payment_status import PaymentStatus

class Donation(db.Model):
    """Donations model for tracking contributions"""
    __tablename__ = 'donations'
    
    donation_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='SET NULL'), index=True)
    
    # Donation details
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), default='KES')
    donation_type = db.Column(db.String(50))  # one-time, monthly, annual
    purpose = db.Column(db.String(100))  # general, crisis_support, operations
    
    # Payment details
    payment_method = db.Column(db.String(50))  # mpesa, card, bank
    payment_status = db.Column(db.String(20), default=PaymentStatus.PENDING)
    payment_reference = db.Column(db.String(100), unique=True)
    mpesa_receipt = db.Column(db.String(100))
    transaction_id = db.Column(db.String(100), unique=True)
    
    # Receipt
    receipt_number = db.Column(db.String(50), unique=True)
    receipt_sent = db.Column(db.Boolean, default=False)
    receipt_sent_at = db.Column(db.DateTime)
    
    # Anonymity
    is_anonymous = db.Column(db.Boolean, default=False)
    display_name = db.Column(db.String(100))
    
    # Metadata
    metadata = db.Column(JSONB, default={})
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    # Relationships
    mpesa_transactions = db.relationship('MpesaTransaction', backref='donation', lazy='dynamic')
    
    __table_args__ = (
        db.Index('idx_donations_user_status', 'user_id', 'payment_status'),
        db.Index('idx_donations_date', 'created_at'),
    )
    
    def generate_receipt_number(self):
        """Generate unique receipt number"""
        import random
        import string
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        self.receipt_number = f"EXM{timestamp}{random_chars}"
        return self.receipt_number
    
    def mark_completed(self, mpesa_receipt=None):
        """Mark donation as completed"""
        self.payment_status = PaymentStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        if mpesa_receipt:
            self.mpesa_receipt = mpesa_receipt
        if not self.receipt_number:
            self.generate_receipt_number()
        db.session.commit()
    
    def mark_failed(self):
        """Mark donation as failed"""
        self.payment_status = PaymentStatus.FAILED
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'donation_id': self.donation_id,
            'amount': float(self.amount),
            'currency': self.currency,
            'donation_type': self.donation_type,
            'purpose': self.purpose,
            'payment_status': self.payment_status,
            'payment_reference': self.payment_reference,
            'mpesa_receipt': self.mpesa_receipt,
            'receipt_number': self.receipt_number,
            'is_anonymous': self.is_anonymous,
            'display_name': self.display_name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def __repr__(self):
        return f'<Donation {self.donation_id}: {self.amount} {self.currency}>'