"""
Donation test fixtures
"""
import pytest
from datetime import datetime, timedelta
from app.models.donation import Donation
from app.constants.payment_status import PaymentStatus

@pytest.fixture
def test_donation(db_session, test_user):
    """Create a test donation"""
    donation = Donation(
        user_id=test_user.user_id,
        amount=1000,
        currency='KES',
        donation_type='one-time',
        purpose='general',
        payment_status=PaymentStatus.COMPLETED,
        is_anonymous=False
    )
    donation.generate_donation_reference()
    donation.generate_receipt_number()
    donation.mark_completed()
    db_session.add(donation)
    db_session.commit()
    
    return donation

@pytest.fixture
def test_donations(db_session, test_user):
    """Create multiple test donations"""
    donations = []
    amounts = [100, 250, 500, 1000, 2000]
    
    for i, amount in enumerate(amounts):
        donation = Donation(
            user_id=test_user.user_id,
            amount=amount,
            currency='KES',
            donation_type='one-time',
            purpose=random.choice(['general', 'crisis_support']),
            payment_status=PaymentStatus.COMPLETED
        )
        donation.generate_donation_reference()
        donation.generate_receipt_number()
        donation.mark_completed()
        db_session.add(donation)
        donations.append(donation)
    
    db_session.commit()
    return donations

@pytest.fixture
def test_pending_donation(db_session, test_user):
    """Create a pending donation"""
    donation = Donation(
        user_id=test_user.user_id,
        amount=500,
        currency='KES',
        donation_type='one-time',
        purpose='general',
        payment_status=PaymentStatus.PENDING
    )
    donation.generate_donation_reference()
    db_session.add(donation)
    db_session.commit()
    
    return donation