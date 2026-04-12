"""
Donation Validator - Validation for donation-related data
"""
from typing import Dict, Any, Tuple

class DonationValidator:
    """Validator for donation data"""

    MIN_AMOUNT = 10
    MAX_AMOUNT = 150000
    ALLOWED_CURRENCIES = ['KES', 'USD', 'EUR', 'GBP']
    ALLOWED_DONATION_TYPES = ['one-time', 'monthly', 'annual']
    ALLOWED_PURPOSES = ['general', 'crisis_support', 'operations', 'development']

    @staticmethod
    def validate_amount(amount) -> Tuple[bool, str]:
        """Validate donation amount"""
        if amount is None:
            return False, "Amount is required"
        
        try:
            amount_float = float(amount)
        except (ValueError, TypeError):
            return False, "Invalid amount format"
        
        if amount_float < DonationValidator.MIN_AMOUNT:
            return False, f"Minimum donation amount is {DonationValidator.MIN_AMOUNT} KES"
        
        if amount_float > DonationValidator.MAX_AMOUNT:
            return False, f"Maximum donation amount is {DonationValidator.MAX_AMOUNT} KES"
        
        return True, ""

    @staticmethod
    def validate_currency(currency: str) -> Tuple[bool, str]:
        """Validate currency"""
        if not currency:
            return True, ""  # Defaults to KES
        
        if currency not in DonationValidator.ALLOWED_CURRENCIES:
            return False, f"Invalid currency. Allowed: {', '.join(DonationValidator.ALLOWED_CURRENCIES)}"
        
        return True, ""

    @staticmethod
    def validate_donation_type(donation_type: str) -> Tuple[bool, str]:
        """Validate donation type"""
        if not donation_type:
            return True, ""  # Defaults to one-time
        
        if donation_type not in DonationValidator.ALLOWED_DONATION_TYPES:
            return False, f"Invalid donation type. Allowed: {', '.join(DonationValidator.ALLOWED_DONATION_TYPES)}"
        
        return True, ""

    @staticmethod
    def validate_purpose(purpose: str) -> Tuple[bool, str]:
        """Validate donation purpose"""
        if not purpose:
            return True, ""  # Defaults to general
        
        if purpose not in DonationValidator.ALLOWED_PURPOSES:
            return False, f"Invalid purpose. Allowed: {', '.join(DonationValidator.ALLOWED_PURPOSES)}"
        
        return True, ""

    @staticmethod
    def validate_donation_data(data: Dict[str, Any]) -> Dict[str, list]:
        """Validate complete donation data"""
        errors = {}
        
        # Amount is required
        if 'amount' not in data:
            errors['amount'] = ["Amount is required"]
        else:
            valid, msg = DonationValidator.validate_amount(data['amount'])
            if not valid:
                errors['amount'] = [msg]
        
        # Currency
        if 'currency' in data:
            valid, msg = DonationValidator.validate_currency(data['currency'])
            if not valid:
                errors['currency'] = [msg]
        
        # Donation type
        if 'donation_type' in data:
            valid, msg = DonationValidator.validate_donation_type(data['donation_type'])
            if not valid:
                errors['donation_type'] = [msg]
        
        # Purpose
        if 'purpose' in data:
            valid, msg = DonationValidator.validate_purpose(data['purpose'])
            if not valid:
                errors['purpose'] = [msg]
        
        # Display name for anonymous donations
        if data.get('is_anonymous') and data.get('display_name'):
            if len(data['display_name']) > 100:
                errors['display_name'] = ["Display name must be less than 100 characters"]
        
        return errors