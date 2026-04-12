"""
Webhook routes - External service callbacks
"""
from flask import Blueprint
from app.controllers.webhook_controller import WebhookController

bp = Blueprint('webhooks', __name__)
controller = WebhookController()

@bp.route('/mpesa/callback', methods=['POST'])
def mpesa_callback():
    """Handle M-Pesa payment callback"""
    return controller.mpesa_callback()

@bp.route('/mpesa/validation', methods=['POST'])
def mpesa_validation():
    """Handle M-Pesa validation callback"""
    return controller.mpesa_validation()

@bp.route('/mpesa/confirmation', methods=['POST'])
def mpesa_confirmation():
    """Handle M-Pesa confirmation callback"""
    return controller.mpesa_confirmation()

@bp.route('/mpesa/timeout', methods=['POST'])
def mpesa_timeout():
    """Handle M-Pesa timeout callback"""
    return controller.mpesa_timeout()

@bp.route('/stripe', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhook"""
    return controller.stripe_webhook()

@bp.route('/sendgrid', methods=['POST'])
def sendgrid_webhook():
    """Handle SendGrid email events"""
    return controller.sendgrid_webhook()

@bp.route('/twilio', methods=['POST'])
def twilio_webhook():
    """Handle Twilio SMS webhook"""
    return controller.twilio_webhook()