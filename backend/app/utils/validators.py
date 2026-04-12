"""
Validation utilities
"""
import re
import phonenumbers
from email_validator import validate_email as validate_email_lib, EmailNotValidError
from datetime import datetime

def validate_email(email):
    """Validate email address"""
    try:
        validation = validate_email_lib(email)
        return True, validation.email
    except EmailNotValidError:
        return False, None

def validate_phone_number(phone, country='KE'):
    """Validate phone number for given country"""
    try:
        parsed = phonenumbers.parse(phone, country)
        if phonenumbers.is_valid_number(parsed):
            # Return in E.164 format
            return True, phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        return False, None
    except phonenumbers.NumberParseException:
        return False, None

def validate_password(password, min_length=8):
    """Validate password strength"""
    errors = []
    
    if len(password) < min_length:
        errors.append(f"Password must be at least {min_length} characters")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")
    
    return len(errors) == 0, errors

def validate_amount(amount, min_amount=10, max_amount=150000):
    """Validate donation amount"""
    try:
        amount_float = float(amount)
        if amount_float < min_amount:
            return False, f"Amount must be at least {min_amount} KES"
        if amount_float > max_amount:
            return False, f"Amount cannot exceed {max_amount} KES"
        return True, amount_float
    except (ValueError, TypeError):
        return False, "Invalid amount format"

def validate_date(date_str, format='%Y-%m-%d'):
    """Validate date string"""
    try:
        date_obj = datetime.strptime(date_str, format)
        return True, date_obj
    except ValueError:
        return False, None

def validate_future_date(date_obj):
    """Check if date is in the future"""
    return date_obj > datetime.now()

def validate_json_schema(data, required_fields):
    """Validate required fields in JSON data"""
    missing = [field for field in required_fields if field not in data]
    if missing:
        return False, f"Missing fields: {', '.join(missing)}"
    return True, None

def sanitize_string(text, max_length=None):
    """Sanitize input string"""
    if text is None:
        return None
    
    # Remove HTML tags
    import re
    text = re.sub(r'<[^>]+>', '', text)
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[:max_length] + '...'
    
    return text

def is_valid_kenyan_id(id_number):
    """Validate Kenyan ID number"""
    if not id_number:
        return False
    
    id_str = str(id_number)
    # Kenyan ID: 7-8 digits, sometimes starting with 1, 2, 3
    return bool(re.match(r'^[1-3]\d{6,7}$', id_str))

def is_valid_passport(passport_number):
    """Validate passport number (Kenyan format)"""
    if not passport_number:
        return False
    
    # Kenyan passport: A followed by 8 digits, or A followed by 7 digits (old)
    return bool(re.match(r'^[A-Z]\d{7,8}$', passport_number.upper()))