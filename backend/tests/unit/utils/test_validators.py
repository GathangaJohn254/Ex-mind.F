"""
Test Validators
"""
import pytest
from app.utils.validators import (
    validate_email, validate_phone_number, validate_password,
    validate_amount, validate_date, validate_future_date
)
from datetime import datetime, timedelta

class TestValidators:
    """Test Validation Functions"""

    def test_validate_email_valid(self):
        """Test valid email validation"""
        valid, email = validate_email('test@example.com')
        assert valid == True
        assert email == 'test@example.com'

    def test_validate_email_invalid(self):
        """Test invalid email validation"""
        valid, email = validate_email('invalid')
        assert valid == False

    def test_validate_phone_valid(self):
        """Test valid phone validation"""
        valid, phone = validate_phone_number('0712345678', 'KE')
        assert valid == True
        assert phone == '+254712345678'

    def test_validate_phone_invalid(self):
        """Test invalid phone validation"""
        valid, phone = validate_phone_number('123', 'KE')
        assert valid == False

    def test_validate_password_valid(self):
        """Test valid password validation"""
        valid, errors = validate_password('Test123!@#')
        assert valid == True
        assert len(errors) == 0

    def test_validate_password_short(self):
        """Test short password validation"""
        valid, errors = validate_password('Test1!')
        assert valid == False
        assert any('8 characters' in e for e in errors)

    def test_validate_password_no_uppercase(self):
        """Test password without uppercase"""
        valid, errors = validate_password('test123!@#')
        assert valid == False
        assert any('uppercase' in e for e in errors)

    def test_validate_password_no_lowercase(self):
        """Test password without lowercase"""
        valid, errors = validate_password('TEST123!@#')
        assert valid == False
        assert any('lowercase' in e for e in errors)

    def test_validate_password_no_number(self):
        """Test password without number"""
        valid, errors = validate_password('TestTest!@#')
        assert valid == False
        assert any('number' in e for e in errors)

    def test_validate_password_no_special(self):
        """Test password without special character"""
        valid, errors = validate_password('Test123456')
        assert valid == False
        assert any('special' in e for e in errors)

    def test_validate_amount_valid(self):
        """Test valid amount validation"""
        valid, amount = validate_amount(100)
        assert valid == True
        assert amount == 100

    def test_validate_amount_too_low(self):
        """Test amount below minimum"""
        valid, msg = validate_amount(5)
        assert valid == False
        assert 'at least' in msg

    def test_validate_amount_too_high(self):
        """Test amount above maximum"""
        valid, msg = validate_amount(200000)
        assert valid == False
        assert 'cannot exceed' in msg

    def test_validate_amount_invalid(self):
        """Test invalid amount format"""
        valid, msg = validate_amount('abc')
        assert valid == False

    def test_validate_date_valid(self):
        """Test valid date validation"""
        valid, date = validate_date('2024-01-15')
        assert valid == True
        assert date is not None

    def test_validate_date_invalid(self):
        """Test invalid date validation"""
        valid, date = validate_date('invalid')
        assert valid == False

    def test_validate_future_date(self):
        """Test future date validation"""
        future = datetime.now() + timedelta(days=1)
        assert validate_future_date(future) == True

        past = datetime.now() - timedelta(days=1)
        assert validate_future_date(past) == False