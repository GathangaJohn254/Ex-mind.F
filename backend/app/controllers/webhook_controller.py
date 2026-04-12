"""
Webhook Controller - External webhook handlers
"""
from flask import request, jsonify
from app.utils.decorators import handle_exceptions
from app.utils.logger import get_logger
from app.services.mpesa_service import MpesaService
from app.services.notification_service import NotificationService

logger = get_logger(__name__)

class WebhookController:
    """Webhook controller for external service callbacks"""

    def __init__(self):
        self.mpesa_service = MpesaService()
        self.notification_service = NotificationService()

    @handle_exceptions
    def mpesa_callback(self):
        """Handle M-Pesa payment callback"""
        data = request.get_json()
        logger.info(f"M-Pesa callback received: {data}")
        
        result = self.mpesa_service.process_callback(data)
        
        if result['success']:
            return jsonify({
                'ResultCode': 0,
                'ResultDesc': 'Success'
            }), 200
        else:
            return jsonify({
                'ResultCode': 1,
                'ResultDesc': result.get('error', 'Processing failed')
            }), 200

    @handle_exceptions
    def mpesa_validation(self):
        """Handle M-Pesa validation callback"""
        data = request.get_json()
        logger.info(f"M-Pesa validation received: {data}")
        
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
    def mpesa_confirmation(self):
        """Handle M-Pesa confirmation callback"""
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
    def mpesa_timeout(self):
        """Handle M-Pesa timeout callback"""
        data = request.get_json()
        logger.warning(f"M-Pesa timeout received: {data}")
        
        self.mpesa_service.handle_timeout(data)
        
        return jsonify({
            'ResultCode': 0,
            'ResultDesc': 'Success'
        }), 200

    @handle_exceptions
    def stripe_webhook(self):
        """Handle Stripe webhook"""
        data = request.get_json()
        event_type = data.get('type')
        
        logger.info(f"Stripe webhook received: {event_type}")
        
        if event_type == 'payment_intent.succeeded':
            # Handle successful payment
            payment_intent = data.get('data', {}).get('object', {})
            # Process payment
            pass
        elif event_type == 'payment_intent.payment_failed':
            # Handle failed payment
            pass
        
        return jsonify({'status': 'received'}), 200

    @handle_exceptions
    def sendgrid_webhook(self):
        """Handle SendGrid email events"""
        data = request.get_json()
        
        for event in data:
            event_type = event.get('event')
            email = event.get('email')
            logger.info(f"Email event: {event_type} for {email}")
            
            if event_type == 'bounce':
                # Handle email bounce
                pass
            elif event_type == 'spamreport':
                # Handle spam report
                pass
        
        return jsonify({'status': 'received'}), 200

    @handle_exceptions
    def twilio_webhook(self):
        """Handle Twilio SMS webhook"""
        data = request.form.to_dict()
        message_sid = data.get('MessageSid')
        from_number = data.get('From')
        body = data.get('Body')
        status = data.get('SmsStatus')
        
        logger.info(f"SMS webhook: {message_sid} - {status}")
        
        # Handle SMS delivery status
        if status == 'delivered':
            # Update SMS delivery status
            pass
        elif status == 'failed':
            # Handle failed SMS
            pass
        
        return jsonify({'status': 'received'}), 200