"""
Test Donation Model
"""
import pytest
from app.models.donation import Donation
from app.constants.payment_status import PaymentStatus

class TestDonationModel:
    """Test Donation Model"""

    def test_create_donation(self, db_session, test_user):
        """Test creating a donation"""
        donation = Donation(
            user_id=test_user.user_id,
            amount=1000,
            currency='KES',
            donation_type='one-time',
            purpose='general'
        )
        db_session.add(donation)
        db_session.commit()
        
        assert donation.donation_id is not None
        assert donation.donation_reference is not None
        assert donation.amount == 1000

    def test_generate_donation_reference(self, db_session, test_user):
        """Test donation reference generation"""
        donation = Donation(user_id=test_user.user_id, amount=500)
        donation.generate_donation_reference()
        
        assert donation.donation_reference is not None
        assert donation.donation_reference.startswith('DON')

    def test_generate_receipt_number(self, db_session, test_user):
        """Test receipt number generation"""
        donation = Donation(user_id=test_user.user_id, amount=500)
        donation.generate_receipt_number()
        
        assert donation.receipt_number is not None
        assert donation.receipt_number.startswith('RCT')

    def test_mark_completed(self, db_session, test_user):
        """Test marking donation as completed"""
        donation = Donation(user_id=test_user.user_id, amount=500)
        donation.mark_completed(mpesa_receipt='TEST123')
        
        assert donation.payment_status == PaymentStatus.COMPLETED
        assert donation.completed_at is not None
        assert donation.mpesa_receipt == 'TEST123'
        assert donation.receipt_number is not None

    def test_mark_failed(self, db_session, test_user):
        """Test marking donation as failed"""
        donation = Donation(user_id=test_user.user_id, amount=500)
        donation.mark_failed('Payment declined')
        
        assert donation.payment_status == PaymentStatus.FAILED
        assert donation.metadata.get('failure_reason') == 'Payment declined'

    def test_donation_to_dict(self, db_session, test_donation):
        """Test donation to dict conversion"""
        donation_dict = test_donation.to_dict()
        assert donation_dict['donation_id'] == test_donation.donation_id
        assert donation_dict['amount'] == float(test_donation.amount)
        assert 'payment_status' in donation_dict