"""
Test M-Pesa Transaction Model
"""
import pytest
from datetime import datetime
from app.models.mpesa_transaction import MpesaTransaction

class TestMpesaTransactionModel:
    """Test M-Pesa Transaction Model"""

    def test_create_transaction(self, db_session, test_user):
        """Test creating M-Pesa transaction"""
        transaction = MpesaTransaction(
            transaction_id='TXN123',
            user_id=test_user.user_id,
            amount=100,
            phone_number='254708374149',
            checkout_request_id='CHECK123',
            status='PENDING'
        )
        db_session.add(transaction)
        db_session.commit()
        
        assert transaction.id is not None
        assert transaction.transaction_id == 'TXN123'
        assert transaction.status == 'PENDING'

    def test_update_from_callback_success(self, db_session, test_user):
        """Test updating from successful callback"""
        transaction = MpesaTransaction(
            transaction_id='TXN123',
            user_id=test_user.user_id,
            amount=100,
            phone_number='254708374149',
            checkout_request_id='CHECK123',
            status='PENDING'
        )
        db_session.add(transaction)
        db_session.commit()
        
        callback_data = {
            'Body': {
                'stkCallback': {
                    'ResultCode': '0',
                    'ResultDesc': 'Success',
                    'CallbackMetadata': {
                        'Item': [
                            {'Name': 'Amount', 'Value': 100},
                            {'Name': 'MpesaReceiptNumber', 'Value': 'REC123'},
                            {'Name': 'PhoneNumber', 'Value': '254708374149'}
                        ]
                    }
                }
            }
        }
        
        transaction.update_from_callback(callback_data)
        
        assert transaction.status == 'SUCCESS'
        assert transaction.mpesa_receipt == 'REC123'
        assert transaction.result_code == '0'

    def test_update_from_callback_failure(self, db_session, test_user):
        """Test updating from failed callback"""
        transaction = MpesaTransaction(
            transaction_id='TXN123',
            user_id=test_user.user_id,
            amount=100,
            phone_number='254708374149',
            checkout_request_id='CHECK123',
            status='PENDING'
        )
        db_session.add(transaction)
        db_session.commit()
        
        callback_data = {
            'Body': {
                'stkCallback': {
                    'ResultCode': '1',
                    'ResultDesc': 'Failed'
                }
            }
        }
        
        transaction.update_from_callback(callback_data)
        
        assert transaction.status == 'FAILED'
        assert transaction.result_code == '1'
        assert transaction.result_desc == 'Failed'

    def test_transaction_to_dict(self, db_session, test_mpesa_transaction):
        """Test transaction to dict conversion"""
        transaction_dict = test_mpesa_transaction.to_dict()
        assert transaction_dict['transaction_id'] == test_mpesa_transaction.transaction_id
        assert transaction_dict['amount'] == float(test_mpesa_transaction.amount)
        assert transaction_dict['status'] == test_mpesa_transaction.status