"""
M-Pesa Transaction model
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class MpesaTransaction(db.Model):
    """M-Pesa transaction tracking"""
    __tablename__ = 'mpesa_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(100), unique=True, nullable=False)
    donation_id = db.Column(db.Integer, db.ForeignKey('donations.donation_id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), index=True)
    
    # Transaction details
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    account_reference = db.Column(db.String(50))
    transaction_desc = db.Column(db.String(200))
    
    # M-Pesa specific fields
    merchant_request_id = db.Column(db.String(100))
    checkout_request_id = db.Column(db.String(100), unique=True)
    response_code = db.Column(db.String(10))
    response_description = db.Column(db.String(200))
    customer_message = db.Column(db.String(200))
    
    # Callback data
    callback_data = db.Column(JSONB)
    result_code = db.Column(db.String(10))
    result_desc = db.Column(db.String(200))
    mpesa_receipt = db.Column(db.String(100))
    transaction_date = db.Column(db.DateTime)
    phone_number_paid = db.Column(db.String(15))
    
    # Status
    status = db.Column(db.String(20), default='PENDING')  # PENDING, SUCCESS, FAILED
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    callback_received_at = db.Column(db.DateTime)
    
    __table_args__ = (
        db.Index('idx_mpesa_checkout', 'checkout_request_id'),
        db.Index('idx_mpesa_status', 'status'),
        db.Index('idx_mpesa_user', 'user_id'),
    )
    
    def update_from_callback(self, callback_data):
        """Update transaction with callback data"""
        self.callback_data = callback_data
        self.callback_received_at = datetime.utcnow()
        
        body = callback_data.get('Body', {})
        stk_callback = body.get('stkCallback', {})
        
        self.result_code = str(stk_callback.get('ResultCode'))
        self.result_desc = stk_callback.get('ResultDesc')
        
        if self.result_code == '0':
            self.status = 'SUCCESS'
            metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
            for item in metadata:
                if item.get('Name') == 'MpesaReceiptNumber':
                    self.mpesa_receipt = item.get('Value')
                elif item.get('Name') == 'TransactionDate':
                    # Convert M-Pesa timestamp (YYYYMMDDHHMMSS) to datetime
                    date_str = str(item.get('Value'))
                    if len(date_str) == 14:
                        self.transaction_date = datetime.strptime(date_str, '%Y%m%d%H%M%S')
                elif item.get('Name') == 'PhoneNumber':
                    self.phone_number_paid = str(item.get('Value'))
                elif item.get('Name') == 'Amount':
                    self.amount = float(item.get('Value'))
        else:
            self.status = 'FAILED'
        
        db.session.commit()
        
        # Update associated donation if exists
        if self.donation_id and self.status == 'SUCCESS':
            from app.models.donation import Donation
            donation = Donation.query.get(self.donation_id)
            if donation:
                donation.mark_completed(
                    mpesa_receipt=self.mpesa_receipt,
                    transaction_id=self.transaction_id
                )
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'transaction_id': self.transaction_id,
            'amount': float(self.amount),
            'phone_number': self.phone_number,
            'status': self.status,
            'mpesa_receipt': self.mpesa_receipt,
            'checkout_request_id': self.checkout_request_id,
            'result_code': self.result_code,
            'result_desc': self.result_desc,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.transaction_date.isoformat() if self.transaction_date else None
        }
    
    def __repr__(self):
        return f'<MpesaTransaction {self.transaction_id}: {self.status}>'