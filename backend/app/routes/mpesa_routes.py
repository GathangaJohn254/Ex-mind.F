"""
M-Pesa Payment Routes
"""
from flask import Blueprint
from app.controllers.mpesa_controller import MpesaController
from app.middleware.auth_middleware import AuthMiddleware

bp = Blueprint('mpesa', __name__)
controller = MpesaController()

# Public routes (callbacks from Safaricom)
@bp.route('/callback', methods=['POST'])
def stk_callback():
    """M-Pesa STK push callback endpoint"""
    return controller.stk_callback()

@bp.route('/validation', methods=['POST'])
def validation():
    """M-Pesa validation endpoint"""
    return controller.validation()

@bp.route('/confirmation', methods=['POST'])
def confirmation():
    """M-Pesa confirmation endpoint"""
    return controller.confirmation()

@bp.route('/timeout', methods=['POST'])
def timeout():
    """M-Pesa timeout endpoint"""
    return controller.timeout()

# Protected routes
@bp.route('/stkpush', methods=['POST'])
@AuthMiddleware.jwt_required
def stk_push():
    """Initiate STK push"""
    return controller.stk_push()

@bp.route('/status/<checkout_request_id>', methods=['GET'])
@AuthMiddleware.jwt_required
def query_status(checkout_request_id):
    """Query transaction status"""
    return controller.query_status(checkout_request_id)

@bp.route('/b2c', methods=['POST'])
@AuthMiddleware.jwt_required
def b2c_payment():
    """Business to Customer payment (admin only)"""
    return controller.b2c_payment()

@bp.route('/account-balance', methods=['GET'])
@AuthMiddleware.jwt_required
def account_balance():
    """Get account balance (admin only)"""
    return controller.account_balance()

@bp.route('/reconcile', methods=['POST'])
@AuthMiddleware.jwt_required
def reconcile():
    """Reconcile transactions (admin only)"""
    return controller.reconcile()