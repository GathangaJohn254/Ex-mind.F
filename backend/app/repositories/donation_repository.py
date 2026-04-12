"""
Donation Repository - Donation database operations
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import func, desc, and_
from app.repositories.base_repository import BaseRepository
from app.models.donation import Donation
from app.constants.payment_status import PaymentStatus
from app.extensions import db

class DonationRepository(BaseRepository[Donation]):
    """Repository for Donation model"""

    def __init__(self):
        super().__init__(Donation)

    def get_user_donations(self, user_id: int, status: str = None,
                           page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get donations for a user"""
        query = Donation.query.filter_by(user_id=user_id)
        if status:
            query = query.filter_by(payment_status=status)
        paginated = query.order_by(desc(Donation.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages
        }

    def get_donation_stats(self, days: int = 30) -> Dict[str, Any]:
        """Get donation statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        donations = Donation.query.filter(
            Donation.completed_at >= start_date,
            Donation.payment_status == PaymentStatus.COMPLETED
        ).all()

        total_amount = sum(float(d.amount) for d in donations)
        total_count = len(donations)

        by_purpose = {}
        for d in donations:
            purpose = d.purpose
            by_purpose[purpose] = by_purpose.get(purpose, 0) + float(d.amount)

        by_type = {}
        for d in donations:
            dtype = d.donation_type
            by_type[dtype] = by_type.get(dtype, 0) + float(d.amount)

        return {
            'total_amount': total_amount,
            'total_donations': total_count,
            'average_amount': total_amount / total_count if total_count > 0 else 0,
            'by_purpose': by_purpose,
            'by_type': by_type
        }

    def get_donation_leaderboard(self, days: int = 30, limit: int = 20) -> List[Dict[str, Any]]:
        """Get top donors leaderboard"""
        from app.models.user import User

        start_date = datetime.utcnow() - timedelta(days=days)

        results = db.session.query(
            User.user_id,
            User.first_name,
            User.last_name,
            User.photo_url,
            func.sum(Donation.amount).label('total_amount'),
            func.count(Donation.donation_id).label('donation_count')
        ).join(
            Donation, Donation.user_id == User.user_id
        ).filter(
            Donation.payment_status == PaymentStatus.COMPLETED,
            Donation.completed_at >= start_date,
            Donation.is_anonymous == False
        ).group_by(
            User.user_id
        ).order_by(
            desc('total_amount')
        ).limit(limit).all()

        return [
            {
                'user_id': r.user_id,
                'name': f"{r.first_name} {r.last_name}",
                'photo_url': r.photo_url,
                'total_amount': float(r.total_amount),
                'donation_count': r.donation_count
            }
            for r in results
        ]

    def get_by_reference(self, reference: str) -> Optional[Donation]:
        """Get donation by reference"""
        return self.get_by(donation_reference=reference)

    def get_by_receipt(self, receipt: str) -> Optional[Donation]:
        """Get donation by receipt number"""
        return self.get_by(receipt_number=receipt)

    def get_pending_receipts(self) -> List[Donation]:
        """Get completed donations that need receipts"""
        return Donation.query.filter(
            Donation.payment_status == PaymentStatus.COMPLETED,
            Donation.receipt_sent == False,
            Donation.receipt_number.isnot(None)
        ).all()