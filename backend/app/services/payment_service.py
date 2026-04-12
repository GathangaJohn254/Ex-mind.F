"""
Payment Service - Handles donation and payment processing
"""
from datetime import datetime, timedelta
from decimal import Decimal
from flask import current_app
from sqlalchemy import func, desc

from app.extensions import db
from app.models.donation import Donation
from app.models.mpesa_transaction import MpesaTransaction
from app.models.user import User
from app.utils.logger import get_logger
from app.constants.payment_status import PaymentStatus
from app.tasks.email_tasks import send_donation_receipt

logger = get_logger(__name__)

class PaymentService:
    """Service for payment operations"""

    def create_donation(self, user_id: int, amount: float, donation_type: str = 'one-time',
                        purpose: str = 'general', is_anonymous: bool = False,
                        display_name: str = None) -> dict:
        """Create a new donation record"""
        try:
            donation = Donation(
                user_id=user_id,
                amount=Decimal(str(amount)),
                currency='KES',
                donation_type=donation_type,
                purpose=purpose,
                is_anonymous=is_anonymous,
                display_name=display_name,
                payment_status=PaymentStatus.PENDING
            )
            donation.generate_donation_reference()

            db.session.add(donation)
            db.session.commit()

            logger.info(f"Donation created: {donation.donation_reference} - {amount} KES")

            return {
                'success': True,
                'donation': donation
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to create donation: {str(e)}")
            return {
                'success': False,
                'error': 'DONATION_CREATE_FAILED',
                'message': 'Failed to create donation'
            }

    def process_successful_payment(self, transaction_id: str, amount: float,
                                   phone: str, receipt: str) -> dict:
        """Process a successful M-Pesa payment"""
        try:
            # Find transaction
            transaction = MpesaTransaction.query.filter_by(
                transaction_id=transaction_id
            ).first()

            if not transaction:
                logger.warning(f"Transaction not found: {transaction_id}")
                return {'success': False, 'error': 'Transaction not found'}

            # Find donation
            donation = None
            if transaction.donation_id:
                donation = Donation.query.get(transaction.donation_id)

            if donation:
                # Mark donation as completed
                donation.mark_completed(mpesa_receipt=receipt, transaction_id=transaction_id)

                # Generate and send receipt
                self.generate_and_send_receipt(donation)

            logger.info(f"Payment processed: {receipt} for {amount} KES")

            return {
                'success': True,
                'donation_id': donation.donation_id if donation else None,
                'receipt_number': donation.receipt_number if donation else None
            }

        except Exception as e:
            logger.error(f"Failed to process payment: {str(e)}")
            return {'success': False, 'error': str(e)}

    def get_user_donations(self, user_id: int, page: int = 1,
                          per_page: int = 20, status: str = None) -> dict:
        """Get user's donations with pagination"""
        query = Donation.query.filter_by(user_id=user_id)

        if status:
            query = query.filter_by(payment_status=status)

        paginated = query.order_by(desc(Donation.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'donations': [d.to_dict() for d in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages,
                'has_next': paginated.has_next,
                'has_prev': paginated.has_prev
            }
        }

    def get_donation(self, donation_id: int, user_id: int = None) -> dict:
        """Get a specific donation"""
        query = Donation.query.filter_by(donation_id=donation_id)

        if user_id:
            query = query.filter_by(user_id=user_id)

        donation = query.first()

        if not donation:
            return {
                'success': False,
                'error': 'NOT_FOUND',
                'message': 'Donation not found'
            }

        return {
            'success': True,
            'donation': donation.to_dict()
        }

    def get_donation_stats(self, timeframe: str = 'month') -> dict:
        """Get donation statistics"""
        now = datetime.utcnow()

        if timeframe == 'week':
            start_date = now - timedelta(days=7)
        elif timeframe == 'month':
            start_date = now - timedelta(days=30)
        elif timeframe == 'year':
            start_date = now - timedelta(days=365)
        else:
            start_date = None

        query = Donation.query.filter_by(payment_status=PaymentStatus.COMPLETED)

        if start_date:
            query = query.filter(Donation.completed_at >= start_date)

        # Get statistics
        stats = query.with_entities(
            func.count(Donation.donation_id).label('total_donations'),
            func.sum(Donation.amount).label('total_amount'),
            func.avg(Donation.amount).label('average_amount'),
            func.max(Donation.amount).label('max_amount'),
            func.min(Donation.amount).label('min_amount')
        ).first()

        # Get daily breakdown
        daily = db.session.query(
            func.date(Donation.completed_at).label('date'),
            func.count(Donation.donation_id).label('count'),
            func.sum(Donation.amount).label('amount')
        ).filter(
            Donation.payment_status == PaymentStatus.COMPLETED
        ).group_by(
            func.date(Donation.completed_at)
        ).order_by(
            desc('date')
        ).limit(30).all()

        return {
            'total_donations': stats.total_donations or 0,
            'total_amount': float(stats.total_amount or 0),
            'average_amount': float(stats.average_amount or 0),
            'max_amount': float(stats.max_amount or 0),
            'min_amount': float(stats.min_amount or 0),
            'daily_breakdown': [
                {'date': d.date.isoformat(), 'count': d.count, 'amount': float(d.amount)}
                for d in daily
            ]
        }

    def get_donation_leaderboard(self, limit: int = 20, timeframe: str = 'month') -> dict:
        """Get top donors leaderboard"""
        now = datetime.utcnow()

        if timeframe == 'month':
            start_date = now - timedelta(days=30)
        elif timeframe == 'year':
            start_date = now - timedelta(days=365)
        else:
            start_date = None

        query = db.session.query(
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
            Donation.is_anonymous == False
        )

        if start_date:
            query = query.filter(Donation.completed_at >= start_date)

        leaderboard = query.group_by(
            User.user_id, User.first_name, User.last_name, User.photo_url
        ).order_by(
            desc('total_amount')
        ).limit(limit).all()

        # Get top donor
        top_donor = leaderboard[0] if leaderboard else None

        return {
            'leaderboard': [
                {
                    'user_id': d.user_id,
                    'name': f"{d.first_name} {d.last_name}",
                    'photo_url': d.photo_url,
                    'total_amount': float(d.total_amount),
                    'donation_count': d.donation_count
                }
                for d in leaderboard
            ],
            'top_donor': {
                'name': f"{top_donor.first_name} {top_donor.last_name}",
                'total_amount': float(top_donor.total_amount)
            } if top_donor else None,
            'total_donors': len(leaderboard),
            'total_amount': sum(float(d.total_amount) for d in leaderboard)
        }

    def get_donation_receipt(self, donation_id: int, user_id: int = None) -> dict:
        """Get donation receipt data"""
        result = self.get_donation(donation_id, user_id)

        if not result['success']:
            return result

        donation = result['donation']

        # Get user details
        from app.models.user import User
        user = User.query.get(donation['user_id'])

        return {
            'success': True,
            'donation': donation,
            'user': {
                'name': f"{user.first_name} {user.last_name}",
                'email': user.email,
                'phone': user.phone
            } if user else None
        }

    def generate_and_send_receipt(self, donation: Donation) -> None:
        """Generate receipt and send to user"""
        try:
            from app.models.user import User
            user = User.query.get(donation.user_id)

            if user and user.email:
                # Send receipt email asynchronously
                send_donation_receipt.delay(
                    donation.donation_id,
                    user.email,
                    float(donation.amount),
                    donation.receipt_number
                )

                # Mark receipt as sent
                donation.receipt_sent = True
                donation.receipt_sent_at = datetime.utcnow()
                db.session.commit()

                logger.info(f"Receipt sent for donation {donation.donation_reference}")

        except Exception as e:
            logger.error(f"Failed to send receipt: {str(e)}")

    def generate_receipt_pdf(self, donation_data: dict) -> bytes:
        """Generate PDF receipt (placeholder)"""
        # This would integrate with a PDF generation library like ReportLab or WeasyPrint
        # For now, return a placeholder
        return b"PDF receipt would be generated here"

    def export_donations(self, start_date: str = None, end_date: str = None) -> dict:
        """Export donations for reporting"""
        query = Donation.query.filter_by(payment_status=PaymentStatus.COMPLETED)

        if start_date:
            query = query.filter(Donation.completed_at >= start_date)
        if end_date:
            query = query.filter(Donation.completed_at <= end_date)

        donations = query.order_by(desc(Donation.completed_at)).all()

        return {
            'donations': [d.to_dict() for d in donations],
            'count': len(donations),
            'total_amount': sum(float(d.amount) for d in donations)
        }