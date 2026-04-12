"""
M-Pesa Repository - M-Pesa transaction database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import desc
from app.repositories.base_repository import BaseRepository
from app.models.mpesa_transaction import MpesaTransaction
from app.extensions import db

class MpesaRepository(BaseRepository[MpesaTransaction]):
    """Repository for MpesaTransaction model"""

    def __init__(self):
        super().__init__(MpesaTransaction)

    def get_by_checkout_id(self, checkout_id: str) -> Optional[MpesaTransaction]:
        """Get transaction by checkout request ID"""
        return self.get_by(checkout_request_id=checkout_id)

    def get_by_receipt(self, receipt: str) -> Optional[MpesaTransaction]:
        """Get transaction by M-Pesa receipt"""
        return self.get_by(mpesa_receipt=receipt)

    def get_pending_transactions(self, minutes: int = 30) -> List[MpesaTransaction]:
        """Get pending transactions older than specified minutes"""
        cutoff = datetime.utcnow() - timedelta(minutes=minutes)
        return MpesaTransaction.query.filter(
            MpesaTransaction.status == 'PENDING',
            MpesaTransaction.created_at < cutoff
        ).limit(100).all()

    def get_user_transactions(self, user_id: int, status: str = None,
                              page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get transactions for a user"""
        query = MpesaTransaction.query.filter_by(user_id=user_id)
        if status:
            query = query.filter_by(status=status)
        paginated = query.order_by(desc(MpesaTransaction.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_transaction_stats(self, days: int = 30) -> Dict[str, Any]:
        """Get transaction statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        transactions = MpesaTransaction.query.filter(
            MpesaTransaction.created_at >= start_date
        ).all()

        total = len(transactions)
        successful = sum(1 for t in transactions if t.status == 'SUCCESS')
        failed = sum(1 for t in transactions if t.status == 'FAILED')
        pending = sum(1 for t in transactions if t.status == 'PENDING')

        total_amount = sum(float(t.amount) for t in transactions if t.status == 'SUCCESS')

        return {
            'total': total,
            'successful': successful,
            'failed': failed,
            'pending': pending,
            'total_amount': total_amount,
            'success_rate': (successful / total * 100) if total > 0 else 0
        }

    def update_callback_data(self, checkout_id: str, callback_data: dict) -> Optional[MpesaTransaction]:
        """Update transaction with callback data"""
        transaction = self.get_by_checkout_id(checkout_id)
        if transaction:
            transaction.update_from_callback(callback_data)
        return transaction