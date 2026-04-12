"""
M-Pesa Payment Controller
"""
from flask import request, jsonify, current_app
from flask_jwt_extended import get_jwt_identity, jwt_required
import logging

from app.services.mpesa_service import MpesaService
from app.services.payment_service import PaymentService
from app.utils.decorators import handle_exceptions, rate_limit, admin_required
from app.utils.validators import validate_phone_number, validate_amount
from app.constants.error_codes import ErrorCodes
from app.utils.logger import get_logger

logger = get_logger(__name__)

class MpesaController:
    """Handle M-Pesa payment operations"""

    def __init__(self):
        self.mpesa_service = MpesaService()
        self.payment_service = PaymentService()

    @jwt_required()
    @rate_limit(limit=10, period=3600)
    @handle_exceptions
    def stk_push(self):
        """Initiate STK push to user's phone"""
        user_id = get_jwt_identity()
        data = request.get_json()

        # Validate required fields
        required_fields = ['amount', 'phone_number']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.MISSING_FIELD,
                    'message': f'{field} is required'
                }), 400

        # Validate phone number
        phone = data['phone_number']
        is_valid, formatted_phone = validate_phone_number(phone, 'KE')
        if not is_valid:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_PHONE,
                'message': 'Invalid Kenyan phone number. Format: 07XXXXXXXX or 2547XXXXXXXX'
            }), 400

        # Validate amount
        is_valid, amount_value = validate_amount(data['amount'])
        if not is_valid:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_AMOUNT,
                'message': amount_value
            }), 400

        # Optional parameters
        account_ref = data.get('account_reference', 'EX-MIND')
        transaction_desc = data.get('transaction_desc', 'Donation to Ex-Mind')
        donation_id = data.get('donation_id')

        # Initiate STK push
        result = self.mpesa_service.stk_push(
            phone_number=formatted_phone,
            amount=amount_value,
            account_reference=account_ref[:12],
            transaction_desc=transaction_desc[:13],
            user_id=user_id,
            donation_id=donation_id
        )

        if result['success']:
            return jsonify({
                'success': True,
                'message': 'STK push initiated. Check your phone to complete payment.',
                'data': {
                    'checkout_request_id': result['checkout_request_id'],
                    'merchant_request_id': result['merchant_request_id'],
                    'response_description': result['response_description'],
                    'customer_message': result.get('customer_message', '')
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MPESA_ERROR,
                'message': result.get('error', 'Failed to initiate payment')
            }), 500

    @handle_exceptions
    def stk_callback(self):
        """Handle M-Pesa STK push callback"""
        data = request.get_json()
        logger.info(f"M-Pesa callback received: {data}")

        try:
            result = self.mpesa_service.process_callback(data)

            if result['success']:
                # Process successful payment
                self.payment_service.process_successful_payment(
                    transaction_id=result['transaction_id'],
                    amount=result['amount'],
                    phone=result['phone'],
                    receipt=result['mpesa_receipt']
                )

                return jsonify({
                    'ResultCode': 0,
                    'ResultDesc': 'Success'
                }), 200
            else:
                # Payment failed
                return jsonify({
                    'ResultCode': 1,
                    'ResultDesc': result.get('error', 'Payment processing failed')
                }), 200
        except Exception as e:
            logger.error(f"Callback processing error: {str(e)}", exc_info=True)
            return jsonify({
                'ResultCode': 1,
                'ResultDesc': 'Internal processing error'
            }), 200

    @handle_exceptions
    def validation(self):
        """Handle M-Pesa validation (for paybill/buy goods)"""
        data = request.get_json()
        logger.info(f"M-Pesa validation received: {data}")

        # Validate transaction
        result = self.mpesa_service.validate_transaction(data)

        if result['success']:
            return jsonify({
                'ResultCode': 0,
                'ResultDesc': 'Success'
            }), 200
        else:
            return jsonify({
                'ResultCode': 1,
                'ResultDesc': result.get('error', 'Validation failed')
            }), 200

    @handle_exceptions
    def confirmation(self):
        """Handle M-Pesa confirmation (for paybill/buy goods)"""
        data = request.get_json()
        logger.info(f"M-Pesa confirmation received: {data}")

        result = self.mpesa_service.confirm_transaction(data)

        if result['success']:
            return jsonify({
                'ResultCode': 0,
                'ResultDesc': 'Success'
            }), 200
        else:
            return jsonify({
                'ResultCode': 1,
                'ResultDesc': result.get('error', 'Confirmation failed')
            }), 200

    @handle_exceptions
    def timeout(self):
        """Handle M-Pesa timeout"""
        data = request.get_json()
        logger.warning(f"M-Pesa timeout received: {data}")

        # Handle timeout - transaction pending but user didn't complete
        self.mpesa_service.handle_timeout(data)

        return jsonify({
            'ResultCode': 0,
            'ResultDesc': 'Success'
        }), 200

    @jwt_required()
    @handle_exceptions
    def query_status(self, checkout_request_id):
        """Query transaction status"""
        user_id = get_jwt_identity()

        result = self.mpesa_service.query_status(checkout_request_id)

        if result['success']:
            return jsonify({
                'success': True,
                'data': result['data']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MPESA_ERROR,
                'message': result.get('error', 'Failed to query transaction')
            }), 500

    @jwt_required()
    @admin_required
    @handle_exceptions
    def b2c_payment(self):
        """Business to Customer payment (admin only)"""
        data = request.get_json()

        required_fields = ['phone_number', 'amount']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': ErrorCodes.MISSING_FIELD,
                    'message': f'{field} is required'
                }), 400

        is_valid, formatted_phone = validate_phone_number(data['phone_number'], 'KE')
        if not is_valid:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_PHONE,
                'message': 'Invalid Kenyan phone number'
            }), 400

        is_valid, amount_value = validate_amount(data['amount'])
        if not is_valid:
            return jsonify({
                'success': False,
                'error': ErrorCodes.INVALID_AMOUNT,
                'message': amount_value
            }), 400

        result = self.mpesa_service.b2c_payment(
            phone_number=formatted_phone,
            amount=amount_value,
            reason=data.get('reason', 'Refund'),
            command_id=data.get('command_id', 'BusinessPayment')
        )

        if result['success']:
            return jsonify({
                'success': True,
                'message': 'B2C payment initiated',
                'data': result['data']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MPESA_ERROR,
                'message': result.get('error', 'Failed to initiate B2C payment')
            }), 500

    @jwt_required()
    @admin_required
    @handle_exceptions
    def account_balance(self):
        """Get M-Pesa account balance (admin only)"""
        result = self.mpesa_service.account_balance()

        if result['success']:
            return jsonify({
                'success': True,
                'data': result['data']
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': ErrorCodes.MPESA_ERROR,
                'message': result.get('error', 'Failed to get account balance')
            }), 500

    @jwt_required()
    @admin_required
    @handle_exceptions
    def reconcile(self):
        """Reconcile pending transactions"""
        result = self.mpesa_service.reconcile_pending_transactions()

        return jsonify({
            'success': True,
            'data': result
        }), 200

    @jwt_required()
    @handle_exceptions
    def simulate_payment(self):
        """Simulate payment (for testing only)"""
        if current_app.config.get('ENV') != 'development':
            return jsonify({
                'success': False,
                'error': 'Forbidden',
                'message': 'Simulation only available in development'
            }), 403

        data = request.get_json()
        user_id = get_jwt_identity()

        result = self.mpesa_service.simulate_payment(
            amount=data.get('amount', 100),
            phone=data.get('phone_number', '254708374149'),
            user_id=user_id
        )

        return jsonify(result), 200