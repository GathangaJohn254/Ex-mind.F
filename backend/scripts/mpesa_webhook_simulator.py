"""
M-Pesa Webhook Simulator - Simulate M-Pesa callbacks for testing
"""
import sys
import os
import json
import requests
import argparse
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils.logger import get_logger

logger = get_logger(__name__)

def simulate_stk_callback(webhook_url, checkout_request_id, result_code='0', amount=100, receipt='TEST123'):
    """Simulate STK push callback"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    
    callback_data = {
        "Body": {
            "stkCallback": {
                "MerchantRequestID": f"MERCHANT_{timestamp}",
                "CheckoutRequestID": checkout_request_id,
                "ResultCode": result_code,
                "ResultDesc": "The service request is processed successfully." if result_code == '0' else "Transaction failed",
                "CallbackMetadata": {
                    "Item": [
                        {"Name": "Amount", "Value": amount},
                        {"Name": "MpesaReceiptNumber", "Value": receipt},
                        {"Name": "TransactionDate", "Value": timestamp},
                        {"Name": "PhoneNumber", "Value": "254708374149"}
                    ]
                } if result_code == '0' else None
            }
        }
    }
    
    try:
        response = requests.post(webhook_url, json=callback_data, timeout=10)
        print(f"Response status: {response.status_code}")
        print(f"Response body: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def simulate_b2c_callback(webhook_url, conversation_id, result_code='0'):
    """Simulate B2C callback"""
    callback_data = {
        "Result": {
            "ResultType": 0,
            "ResultCode": result_code,
            "ResultDesc": "The service request is processed successfully." if result_code == '0' else "Transaction failed",
            "OriginatorConversationID": conversation_id,
            "ConversationID": f"CONV_{conversation_id}",
            "TransactionID": f"TXN_{conversation_id}",
            "ResultParameters": {
                "ResultParameter": [
                    {"Key": "TransactionAmount", "Value": "100"},
                    {"Key": "TransactionReceipt", "Value": "TEST123"},
                    {"Key": "ReceiverPartyPublicName", "Value": "John Doe"}
                ]
            }
        }
    }
    
    try:
        response = requests.post(webhook_url, json=callback_data, timeout=10)
        print(f"Response status: {response.status_code}")
        print(f"Response body: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def simulate_validation_callback(webhook_url):
    """Simulate validation callback"""
    validation_data = {
        "TransactionType": "PayBill",
        "TransID": "TEST123",
        "TransTime": datetime.now().strftime('%Y%m%d%H%M%S'),
        "TransAmount": "100",
        "BusinessShortCode": "174379",
        "BillRefNumber": "EX-MIND",
        "InvoiceNumber": "",
        "OrgAccountBalance": "50000",
        "ThirdPartyTransID": "",
        "MSISDN": "254708374149",
        "FirstName": "John",
        "MiddleName": "",
        "LastName": "Doe"
    }
    
    try:
        response = requests.post(webhook_url, json=validation_data, timeout=10)
        print(f"Response status: {response.status_code}")
        print(f"Response body: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def simulate_confirmation_callback(webhook_url):
    """Simulate confirmation callback"""
    confirmation_data = {
        "TransactionType": "PayBill",
        "TransID": "TEST123",
        "TransTime": datetime.now().strftime('%Y%m%d%H%M%S'),
        "TransAmount": "100",
        "BusinessShortCode": "174379",
        "BillRefNumber": "EX-MIND",
        "InvoiceNumber": "",
        "OrgAccountBalance": "50000",
        "ThirdPartyTransID": "",
        "MSISDN": "254708374149",
        "FirstName": "John",
        "MiddleName": "",
        "LastName": "Doe"
    }
    
    try:
        response = requests.post(webhook_url, json=confirmation_data, timeout=10)
        print(f"Response status: {response.status_code}")
        print(f"Response body: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='M-Pesa Webhook Simulator')
    parser.add_argument('--url', required=True, help='Webhook URL')
    parser.add_argument('--type', choices=['stk', 'b2c', 'validation', 'confirmation'], default='stk', help='Callback type')
    parser.add_argument('--checkout-id', help='Checkout Request ID (for STK)')
    parser.add_argument('--conversation-id', help='Conversation ID (for B2C)')
    parser.add_argument('--result', choices=['success', 'failed'], default='success', help='Result status')
    parser.add_argument('--amount', type=float, default=100, help='Amount (for STK)')
    parser.add_argument('--receipt', default='TEST123', help='Receipt number (for STK)')
    
    args = parser.parse_args()
    
    result_code = '0' if args.result == 'success' else '1'
    
    print(f"\nSimulating {args.type.upper()} callback to {args.url}")
    print("-" * 50)
    
    if args.type == 'stk':
        if not args.checkout_id:
            print("Error: --checkout-id is required for STK callback")
            sys.exit(1)
        success = simulate_stk_callback(args.url, args.checkout_id, result_code, args.amount, args.receipt)
    elif args.type == 'b2c':
        if not args.conversation_id:
            print("Error: --conversation-id is required for B2C callback")
            sys.exit(1)
        success = simulate_b2c_callback(args.url, args.conversation_id, result_code)
    elif args.type == 'validation':
        success = simulate_validation_callback(args.url)
    elif args.type == 'confirmation':
        success = simulate_confirmation_callback(args.url)
    
    if success:
        print("\n✓ Callback sent successfully")
    else:
        print("\n✗ Failed to send callback")