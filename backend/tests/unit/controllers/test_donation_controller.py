"""
Test Donation Controller
"""
import pytest
import json
from unittest.mock import patch, MagicMock
from flask import Flask
from app.controllers.donation_controller import DonationController

class TestDonationController:
    """Test Donation Controller"""

    @pytest.fixture
    def controller(self):
        """Create donation controller instance"""
        return DonationController()

    @pytest.fixture
    def app(self):
        """Create Flask app for testing"""
        app = Flask(__name__)
        app.config['TESTING'] = True
        return app

    @patch('app.services.payment_service.PaymentService.create_donation')
    @patch('app.services.mpesa_service.MpesaService.stk_push')
    def test_create_donation_mpesa_success(self, mock_mpesa, mock_create, controller, app):
        """Test creating donation with M-Pesa"""
        mock_create.return_value = {
            'success': True,
            'donation': MagicMock(donation_reference='DON123', donation_id=1, to_dict=lambda: {'donation_id': 1})
        }
        mock_mpesa.return_value = {
            'success': True,
            'checkout_request_id': 'CHECK123',
            'merchant_request_id': 'MERCH123',
            'response_description': 'Success'
        }
        
        data = {
            'amount': 500,
            'payment_method': 'mpesa',
            'phone_number': '254708374149'
        }
        
        with app.test_request_context(json=data):
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.create_donation()
                data_res = json.loads(response[0].data)
                assert response[1] == 201
                assert data_res['success'] == True

    @patch('app.services.payment_service.PaymentService.get_user_donations')
    def test_get_donations(self, mock_get, controller, app):
        """Test getting user donations"""
        mock_get.return_value = {
            'donations': [{'donation_id': 1, 'amount': 100}],
            'pagination': {'page': 1, 'total': 1}
        }
        
        with app.test_request_context():
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.get_donations()
                data = json.loads(response[0].data)
                assert response[1] == 200
                assert data['success'] == True

    @patch('app.services.payment_service.PaymentService.get_donation')
    def test_get_donation_not_found(self, mock_get, controller, app):
        """Test getting non-existent donation"""
        mock_get.return_value = {'success': False, 'error': 'NOT_FOUND', 'message': 'Donation not found'}
        
        with app.test_request_context():
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.get_donation(999)
                data = json.loads(response[0].data)
                assert response[1] == 404
                assert data['success'] == False

    def test_create_donation_missing_amount(self, controller, app):
        """Test creating donation without amount"""
        with app.test_request_context(json={}):
            with patch('flask_jwt_extended.get_jwt_identity', return_value=1):
                response = controller.create_donation()
                data = json.loads(response[0].data)
                assert response[1] == 400
                assert 'amount' in data['message'].lower()

    @patch('app.services.payment_service.PaymentService.get_donation_stats')
    def test_get_stats(self, mock_stats, controller, app):
        """Test getting donation statistics"""
        mock_stats.return_value = {
            'total_amount': 5000,
            'total_donations': 10,
            'average_amount': 500
        }
        
        with app.test_request_context():
            response = controller.get_stats()
            data = json.loads(response[0].data)
            assert response[1] == 200
            assert data['success'] == True