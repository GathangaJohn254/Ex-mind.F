"""
Payment verification background tasks
"""
from app.tasks import celery
from app.services.mpesa_service import MpesaService
from app.models.mpesa_transaction import MpesaTransaction
from app.extensions import db
import logging

logger = logging.getLogger(__name__)

@celery.task(bind=True, max_retries=3)
def verify_pending_transactions(self):
    """Verify status of pending transactions"""
    try:
        # Find pending transactions older than 5 minutes
        from datetime import datetime, timedelta
        cutoff = datetime.utcnow() - timedelta(minutes=5)
        
        pending = MpesaTransaction.query.filter(
            MpesaTransaction.status == 'PENDING',
            MpesaTransaction.created_at < cutoff
        ).limit(50).all()
        
        mpesa_service = MpesaService()
        
        for transaction in pending:
            try:
                result = mpesa_service.query_status(transaction.checkout_request_id)
                if result['success']:
                    logger.info(f"Verified transaction {transaction.transaction_id}")
            except Exception as e:
                logger.error(f"Failed to verify {transaction.transaction_id}: {str(e)}")
        
        return f"Verified {len(pending)} transactions"
    except Exception as e:
        logger.error(f"Verification task failed: {str(e)}")
        self.retry(countdown=60)

@celery.task
def process_donation_receipts():
    """Generate and send donation receipts"""
    from app.services.payment_service import PaymentService
    service = PaymentService()
    
    # Find completed donations without receipts
    from app.models.donation import Donation
    from app.constants.payment_status import PaymentStatus
    
    donations = Donation.query.filter(
        Donation.payment_status == PaymentStatus.COMPLETED,
        Donation.receipt_sent == False,
        Donation.receipt_number.isnot(None)
    ).limit(100).all()
    
    for donation in donations:
        try:
            service.send_receipt(donation.donation_id)
            logger.info(f"Receipt sent for donation {donation.donation_id}")
        except Exception as e:
            logger.error(f"Failed to send receipt for {donation.donation_id}: {str(e)}")
    
    return f"Processed {len(donations)} receipts"