"""
Donation Controller
"""
from flask import request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity
import pandas as pd
from io import BytesIO

from app.services.payment_service import PaymentService
from app.services.mpesa_service import MpesaService
from app.utils.decorators import handle_exceptions, rate_limit
from app.constants.error_codes import ErrorCodes
from app.constants.messages import Messages
from app.utils.logger import get_logger
from app.utils.validators import validate_amount

logger = get_logger(__name__)

class DonationController:
    """Donation controller handling all donation operations"""

    def __init__(self):
        self.payment_service = PaymentService()
        self.mpesa_service = MpesaService()

    @handle_exceptions
    def get_donations(self):
        """Get user's donations"""
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')

        result = self.payment_service.get_user_donations(
            user_id=user_id,
            page=page,
            per_page=per_page,
            status=status
        )

        return jsonify({
            'success': True,
            'data': result['donations'],
            'pagination': result['pagination']
        }), 200

    @handle_exceptions
    def get_donation(self, donation_id):
        """Get specific donation"""
        user_id = get_jwt_identity()

        result = self.payment_service.get_donation(donation_id, user_id)

        if result['success']:
            return jsonify({
                'success': True,
                'data': result['donation']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @handle_exceptions
    @rate_limit(limit=10, period=3600)
    def create_donation(self):
        """Create a new donation"""
        user_id = get_jwt_identity()
        data = request.get_json()

        # Validate required fields
        if 'amount' not in data:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MISSING_FIELD,
                'message': 'Amount is required'
            }), 400

        # Validate amount
        is_valid, result = validate_amount(data['amount'])
        if not is_valid:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_AMOUNT,
                'message': result
            }), 400

        # Get optional fields
        donation_type = data.get('donation_type', 'one-time')
        purpose = data.get('purpose', 'general')
        is_anonymous = data.get('is_anonymous', False)
        display_name = data.get('display_name')
        payment_method = data.get('payment_method', 'mpesa')

        # Create donation record
        donation_result = self.payment_service.create_donation(
            user_id=user_id,
            amount=float(data['amount']),
            donation_type=donation_type,
            purpose=purpose,
            is_anonymous=is_anonymous,
            display_name=display_name
        )

        if not donation_result['success']:
            return jsonify({
                'success': False,
                'error': donation_result.get('error'),
                'message': donation_result.get('message')
            }), 400

        donation = donation_result['donation']

        # Initiate payment based on method
        if payment_method == 'mpesa':
            if 'phone_number' not in data:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.MISSING_FIELD,
                    'message': 'Phone number is required for M-Pesa payment'
                }), 400

            # Initiate STK push
            payment_result = self.mpesa_service.stk_push(
                phone_number=data['phone_number'],
                amount=float(data['amount']),
                account_reference=f"EXM-{donation.donation_reference}",
                transaction_desc=f"Donation to Ex-Mind",
                user_id=user_id,
                donation_id=donation.donation_id
            )

            if payment_result['success']:
                return jsonify({
                    'success': True,
                    'message': Messages.PAYMENT_INITIATED,
                    'data': {
                        'donation': donation.to_dict(),
                        'payment': {
                            'checkout_request_id': payment_result['checkout_request_id'],
                            'merchant_request_id': payment_result['merchant_request_id'],
                            'response_description': payment_result['response_description']
                        }
                    }
                }), 201
            else:
                # Donation created but payment failed
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.PAYMENT_FAILED,
                    'message': 'Donation created but payment initiation failed',
                    'data': {'donation': donation.to_dict()}
                }), 400

        else:
            # Other payment methods (card, bank) - placeholder
            return jsonify({
                'success': True,
                'message': Messages.DONATION_CREATED,
                'data': {'donation': donation.to_dict()}
            }), 201

    @handle_exceptions
    def get_receipt(self, donation_id):
        """Get donation receipt"""
        user_id = get_jwt_identity()

        result = self.payment_service.get_donation_receipt(donation_id, user_id)

        if result['success']:
            # Generate PDF receipt
            pdf_data = self.payment_service.generate_receipt_pdf(result['donation'])

            return send_file(
                BytesIO(pdf_data),
                mimetype='application/pdf',
                as_attachment=True,
                download_name=f"receipt_{result['donation']['receipt_number']}.pdf"
            )
        else:
            return jsonify({
                'success': False,
                'error': result.get('error'),
                'message': result.get('message')
            }), 404

    @handle_exceptions
    def get_stats(self):
        """Get donation statistics"""
        timeframe = request.args.get('timeframe', 'month')  # week, month, year, all

        result = self.payment_service.get_donation_stats(timeframe)

        return jsonify({
            'success': True,
            'data': result
        }), 200

    @handle_exceptions
    def export_donations(self):
        """Export donations data (admin only)"""
        user_id = get_jwt_identity()

        # Check if admin
        from app.models.user import User
        user = User.query.get(user_id)
        if not user or not user.is_admin:
            return jsonify({
                'success': False,
                'error': ErrorCodes.PERMISSION_DENIED,
                'message': 'Admin access required'
            }), 403

        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        format_type = request.args.get('format', 'csv')

        result = self.payment_service.export_donations(start_date, end_date)

        if format_type == 'csv':
            # Create CSV
            df = pd.DataFrame(result['donations'])
            csv_data = df.to_csv(index=False)

            return send_file(
                BytesIO(csv_data.encode()),
                mimetype='text/csv',
                as_attachment=True,
                download_name=f"donations_export_{datetime.now().strftime('%Y%m%d')}.csv"
            )
        elif format_type == 'excel':
            df = pd.DataFrame(result['donations'])
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Donations', index=False)
            output.seek(0)

            return send_file(
                output,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name=f"donations_export_{datetime.now().strftime('%Y%m%d')}.xlsx"
            )
        else:
            return jsonify({
                'success': True,
                'data': result['donations'],
                'count': result['count'],
                'total_amount': result['total_amount']
            }), 200

    @handle_exceptions
    def get_leaderboard(self):
        """Get donation leaderboard"""
        limit = request.args.get('limit', 20, type=int)
        timeframe = request.args.get('timeframe', 'month')  # month, year, all

        result = self.payment_service.get_donation_leaderboard(limit, timeframe)

        return jsonify({
            'success': True,
            'data': result['leaderboard'],
            'top_donor': result['top_donor'],
            'total_donors': result['total_donors'],
            'total_amount': result['total_amount']
        }), 200