"""
M-Pesa Integration Service
"""
import requests
import base64
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from flask import current_app

from app.models.mpesa_transaction import MpesaTransaction
from app.models.donation import Donation
from app.extensions import db
from app.utils.logger import get_logger
from app.utils.cache import cache

logger = get_logger(__name__)

class MpesaService:
    """Service for M-Pesa Daraja API integration"""

    def __init__(self):
        self.env = current_app.config.get('MPESA_ENVIRONMENT', 'sandbox')
        self.consumer_key = current_app.config.get('MPESA_CONSUMER_KEY')
        self.consumer_secret = current_app.config.get('MPESA_CONSUMER_SECRET')
        self.passkey = current_app.config.get('MPESA_PASSKEY')
        self.shortcode = current_app.config.get('MPESA_SHORTCODE', '174379')
        self.callback_url = current_app.config.get('MPESA_CALLBACK_URL')

        # Base URLs
        if self.env == 'production':
            self.base_url = 'https://api.safaricom.co.ke'
        else:
            self.base_url = 'https://sandbox.safaricom.co.ke'

    @cache.memoize(timeout=3500)  # Cache token for 58 minutes (expires in 1 hour)
    def _get_access_token(self) -> Optional[str]:
        """Get OAuth access token from Safaricom"""
        try:
            auth = base64.b64encode(
                f"{self.consumer_key}:{self.consumer_secret}".encode()
            ).decode('utf-8')

            url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
            headers = {'Authorization': f'Basic {auth}'}

            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            data = response.json()
            token = data.get('access_token')

            if token:
                logger.info("M-Pesa access token obtained successfully")
                return token
            else:
                logger.error("No access token in response")
                return None

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get access token: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting access token: {str(e)}")
            return None

    def _generate_password(self, timestamp: str) -> str:
        """Generate password for STK push"""
        data = f"{self.shortcode}{self.passkey}{timestamp}"
        return base64.b64encode(data.encode()).decode('utf-8')

    def stk_push(self, phone_number: str, amount: float,
                 account_reference: str = "EX-MIND",
                 transaction_desc: str = "Donation",
                 user_id: Optional[int] = None,
                 donation_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Initiate STK push to customer's phone
        """
        token = self._get_access_token()
        if not token:
            return {'success': False, 'error': 'Failed to authenticate with M-Pesa'}

        # Format phone number to 254XXXXXXXXX
        if phone_number.startswith('0'):
            phone = '254' + phone_number[1:]
        elif phone_number.startswith('+254'):
            phone = phone_number[1:]
        elif phone_number.startswith('254'):
            phone = phone_number
        else:
            phone = phone_number

        # Generate timestamp
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password = self._generate_password(timestamp)

        # Prepare request
        url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        payload = {
            'BusinessShortCode': self.shortcode,
            'Password': password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': int(amount),
            'PartyA': phone,
            'PartyB': self.shortcode,
            'PhoneNumber': phone,
            'CallBackURL': f"{self.callback_url}/api/v1/mpesa/callback",
            'AccountReference': account_reference[:12],  # Max 12 chars
            'TransactionDesc': transaction_desc[:13]   # Max 13 chars
        }

        try:
            logger.info(f"Sending STK push request for {amount} KES to {phone}")
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()

            # Save transaction
            transaction = MpesaTransaction(
                transaction_id=result.get('CheckoutRequestID'),
                donation_id=donation_id,
                user_id=user_id,
                amount=amount,
                phone_number=phone,
                account_reference=account_reference,
                transaction_desc=transaction_desc,
                merchant_request_id=result.get('MerchantRequestID'),
                checkout_request_id=result.get('CheckoutRequestID'),
                response_code=result.get('ResponseCode'),
                response_description=result.get('ResponseDescription'),
                customer_message=result.get('CustomerMessage'),
                status='PENDING'
            )
            db.session.add(transaction)
            db.session.commit()

            logger.info(f"STK push initiated: {result.get('CheckoutRequestID')}")

            return {
                'success': True,
                'checkout_request_id': result.get('CheckoutRequestID'),
                'merchant_request_id': result.get('MerchantRequestID'),
                'response_description': result.get('ResponseDescription'),
                'customer_message': result.get('CustomerMessage')
            }

        except requests.exceptions.RequestException as e:
            logger.error(f"STK push request failed: {str(e)}")
            return {'success': False, 'error': 'Payment request failed. Please try again.'}
        except Exception as e:
            logger.error(f"STK push error: {str(e)}")
            return {'success': False, 'error': str(e)}

    def query_status(self, checkout_request_id: str) -> Dict[str, Any]:
        """Query the status of an STK push transaction"""
        token = self._get_access_token()
        if not token:
            return {'success': False, 'error': 'Failed to authenticate'}

        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password = self._generate_password(timestamp)

        url = f"{self.base_url}/mpesa/stkpushquery/v1/query"
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        payload = {
            'BusinessShortCode': self.shortcode,
            'Password': password,
            'Timestamp': timestamp,
            'CheckoutRequestID': checkout_request_id
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()

            # Update transaction
            transaction = MpesaTransaction.query.filter_by(
                checkout_request_id=checkout_request_id
            ).first()

            if transaction:
                transaction.result_code = str(result.get('ResultCode'))
                transaction.result_desc = result.get('ResultDesc')
                if result.get('ResultCode') == '0':
                    transaction.status = 'SUCCESS'
                    # Extract metadata if available
                    if result.get('CallbackMetadata'):
                        metadata = result['CallbackMetadata'].get('Item', [])
                        for item in metadata:
                            if item.get('Name') == 'MpesaReceiptNumber':
                                transaction.mpesa_receipt = item.get('Value')
                            elif item.get('Name') == 'TransactionDate':
                                date_str = str(item.get('Value'))
                                if len(date_str) == 14:
                                    transaction.transaction_date = datetime.strptime(date_str, '%Y%m%d%H%M%S')
                db.session.commit()

            logger.info(f"Status query for {checkout_request_id}: {result.get('ResultCode')}")

            return {
                'success': True,
                'data': result
            }

        except Exception as e:
            logger.error(f"Status query failed: {str(e)}")
            return {'success': False, 'error': str(e)}

    def process_callback(self, callback_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process M-Pesa callback data"""
        try:
            body = callback_data.get('Body', {})
            stk_callback = body.get('stkCallback', {})

            checkout_id = stk_callback.get('CheckoutRequestID')
            result_code = str(stk_callback.get('ResultCode'))
            result_desc = stk_callback.get('ResultDesc')

            # Find transaction
            transaction = MpesaTransaction.query.filter_by(
                checkout_request_id=checkout_id
            ).first()

            if not transaction:
                logger.error(f"Transaction not found: {checkout_id}")
                return {'success': False, 'error': 'Transaction not found'}

            # Update transaction with callback data
            transaction.callback_data = callback_data
            transaction.callback_received_at = datetime.utcnow()
            transaction.result_code = result_code
            transaction.result_desc = result_desc

            if result_code == '0':
                transaction.status = 'SUCCESS'

                # Extract metadata
                metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
                amount = None
                receipt = None
                phone = None

                for item in metadata:
                    name = item.get('Name')
                    if name == 'Amount':
                        amount = item.get('Value')
                    elif name == 'MpesaReceiptNumber':
                        receipt = item.get('Value')
                        transaction.mpesa_receipt = receipt
                    elif name == 'PhoneNumber':
                        phone = item.get('Value')
                        transaction.phone_number_paid = str(phone)
                    elif name == 'TransactionDate':
                        date_str = str(item.get('Value'))
                        if len(date_str) == 14:
                            transaction.transaction_date = datetime.strptime(date_str, '%Y%m%d%H%M%S')

                db.session.commit()

                # Update associated donation
                if transaction.donation_id:
                    donation = Donation.query.get(transaction.donation_id)
                    if donation:
                        donation.mark_completed(
                            mpesa_receipt=receipt,
                            transaction_id=transaction.transaction_id
                        )

                logger.info(f"Payment successful: {receipt} for {amount} KES")

                return {
                    'success': True,
                    'transaction_id': transaction.transaction_id,
                    'amount': amount,
                    'phone': phone,
                    'mpesa_receipt': receipt
                }
            else:
                transaction.status = 'FAILED'
                db.session.commit()

                logger.warning(f"Payment failed: {result_code} - {result_desc}")

                return {
                    'success': False,
                    'error': result_desc
                }

        except Exception as e:
            logger.error(f"Callback processing error: {str(e)}", exc_info=True)
            return {'success': False, 'error': str(e)}

    def validate_transaction(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate transaction for paybill/buy goods"""
        # Implement validation logic
        # Check account number, amount limits, etc.
        return {'success': True}

    def confirm_transaction(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Confirm transaction for paybill/buy goods"""
        try:
            # Extract transaction details
            transaction_type = data.get('TransactionType')
            trans_id = data.get('TransID')
            trans_time = data.get('TransTime')
            trans_amount = data.get('TransAmount')
            business_shortcode = data.get('BusinessShortCode')
            bill_ref_number = data.get('BillRefNumber')
            invoice_number = data.get('InvoiceNumber')
            org_account_balance = data.get('OrgAccountBalance')
            third_party_trans_id = data.get('ThirdPartyTransID')
            msisdn = data.get('MSISDN')
            first_name = data.get('FirstName')
            middle_name = data.get('MiddleName')
            last_name = data.get('LastName')

            # Create M-Pesa transaction record
            transaction = MpesaTransaction(
                transaction_id=trans_id,
                amount=float(trans_amount),
                phone_number=msisdn,
                account_reference=bill_ref_number,
                transaction_desc=transaction_type,
                status='SUCCESS',
                mpesa_receipt=trans_id,
                transaction_date=datetime.strptime(trans_time, '%Y%m%d%H%M%S')
            )
            db.session.add(transaction)
            db.session.commit()

            logger.info(f"Paybill transaction confirmed: {trans_id}")

            return {'success': True}

        except Exception as e:
            logger.error(f"Confirmation error: {str(e)}")
            return {'success': False, 'error': str(e)}

    def handle_timeout(self, data: Dict[str, Any]) -> None:
        """Handle transaction timeout"""
        checkout_id = data.get('CheckoutRequestID')
        transaction = MpesaTransaction.query.filter_by(
            checkout_request_id=checkout_id
        ).first()

        if transaction:
            transaction.status = 'TIMEOUT'
            transaction.result_desc = 'Transaction timed out - user did not complete payment'
            db.session.commit()
            logger.info(f"Transaction timeout: {checkout_id}")

    def b2c_payment(self, phone_number: str, amount: float,
                    reason: str = "Refund",
                    command_id: str = "BusinessPayment") -> Dict[str, Any]:
        """Business to Customer payment"""
        token = self._get_access_token()
        if not token:
            return {'success': False, 'error': 'Failed to authenticate'}

        # Format phone number
        if phone_number.startswith('0'):
            phone = '254' + phone_number[1:]
        else:
            phone = phone_number

        url = f"{self.base_url}/mpesa/b2c/v1/paymentrequest"
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        # B2C command IDs:
        # BusinessPayment: Pay a business
        # SalaryPayment: Pay employees
        # PromotionPayment: Send promotions

        payload = {
            'InitiatorName': current_app.config.get('MPESA_INITIATOR_NAME'),
            'SecurityCredential': current_app.config.get('MPESA_INITIATOR_PASSWORD'),
            'CommandID': command_id,
            'Amount': int(amount),
            'PartyA': self.shortcode,
            'PartyB': phone,
            'Remarks': reason[:100],
            'QueueTimeOutURL': f"{self.callback_url}/api/v1/mpesa/timeout",
            'ResultURL': f"{self.callback_url}/api/v1/mpesa/confirmation",
            'Occasion': reason[:50]
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()

            logger.info(f"B2C payment initiated: {result.get('ConversationID')}")

            return {
                'success': True,
                'data': result
            }

        except Exception as e:
            logger.error(f"B2C payment error: {str(e)}")
            return {'success': False, 'error': str(e)}

    def account_balance(self) -> Dict[str, Any]:
        """Get account balance"""
        token = self._get_access_token()
        if not token:
            return {'success': False, 'error': 'Failed to authenticate'}

        url = f"{self.base_url}/mpesa/accountbalance/v1/query"
        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        payload = {
            'Initiator': current_app.config.get('MPESA_INITIATOR_NAME'),
            'SecurityCredential': current_app.config.get('MPESA_INITIATOR_PASSWORD'),
            'CommandID': 'AccountBalance',
            'PartyA': self.shortcode,
            'IdentifierType': '4',
            'Remarks': 'Balance Query',
            'QueueTimeOutURL': f"{self.callback_url}/api/v1/mpesa/timeout",
            'ResultURL': f"{self.callback_url}/api/v1/mpesa/confirmation"
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()

            return {
                'success': True,
                'data': result
            }

        except Exception as e:
            logger.error(f"Account balance error: {str(e)}")
            return {'success': False, 'error': str(e)}

    def reconcile_pending_transactions(self) -> Dict[str, Any]:
        """Reconcile pending transactions"""
        pending = MpesaTransaction.query.filter(
            MpesaTransaction.status == 'PENDING',
            MpesaTransaction.created_at < datetime.utcnow() - timedelta(minutes=30)
        ).limit(50).all()

        results = []
        for transaction in pending:
            result = self.query_status(transaction.checkout_request_id)
            results.append({
                'transaction_id': transaction.transaction_id,
                'status': result.get('status', 'unknown')
            })

        return {
            'reconciled': len(pending),
            'results': results
        }

    def simulate_payment(self, amount: float, phone: str, user_id: int) -> Dict[str, Any]:
        """Simulate a successful payment (for testing)"""
        import uuid

        # Create mock transaction
        checkout_id = f"ws_CO_{datetime.now().timestamp()}"
        receipt = f"SIMU{datetime.now().strftime('%Y%m%d%H%M%S')}"

        transaction = MpesaTransaction(
            transaction_id=checkout_id,
            donation_id=None,
            user_id=user_id,
            amount=amount,
            phone_number=phone,
            checkout_request_id=checkout_id,
            status='SUCCESS',
            mpesa_receipt=receipt
        )
        db.session.add(transaction)
        db.session.commit()

        logger.info(f"Simulated payment: {receipt} for {amount} KES")

        return {
            'success': True,
            'checkout_request_id': checkout_id,
            'mpesa_receipt': receipt,
            'amount': amount,
            'message': 'Simulated payment successful'
        }