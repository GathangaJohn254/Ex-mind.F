"""
User Validator - Validation for user-related data
"""
import re
from datetime import datetime
from typing import Dict, Any, Tuple

class UserValidator:
    """Validator for user data"""

    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """Validate email format"""
        if not email:
            return False, "Email is required"
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        
        return True, ""

    @staticmethod
    def validate_phone(phone: str) -> Tuple[bool, str]:
        """Validate phone number (Kenyan format)"""
        if not phone:
            return True, ""  # Phone is optional
        
        # Kenyan phone formats: 07XXXXXXXX, 2547XXXXXXXX, +2547XXXXXXXX
        pattern = r'^(?:0|\+?254)7\d{8}$'
        if not re.match(pattern, phone):
            return False, "Invalid Kenyan phone number format"
        
        return True, ""

    @staticmethod
    def validate_password(password: str) -> Tuple[bool, list]:
        """Validate password strength"""
        errors = []
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters")
        
        if not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")
        
        if not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")
        
        if not re.search(r'\d', password):
            errors.append("Password must contain at least one number")
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("Password must contain at least one special character")
        
        return len(errors) == 0, errors

    @staticmethod
    def validate_name(name: str, field: str = "Name") -> Tuple[bool, str]:
        """Validate name fields"""
        if not name or not name.strip():
            return False, f"{field} is required"
        
        if len(name) < 2:
            return False, f"{field} must be at least 2 characters"
        
        if len(name) > 100:
            return False, f"{field} must be less than 100 characters"
        
        # Only letters, spaces, hyphens, apostrophes
        if not re.match(r'^[a-zA-Z\s\-\']+$', name):
            return False, f"{field} can only contain letters, spaces, hyphens, and apostrophes"
        
        return True, ""

    @staticmethod
    def validate_date_of_birth(dob: str) -> Tuple[bool, str]:
        """Validate date of birth"""
        if not dob:
            return True, ""  # Optional
        
        try:
            dob_date = datetime.strptime(dob, '%Y-%m-%d').date()
            today = datetime.now().date()
            age = today.year - dob_date.year - ((today.month, today.day) < (dob_date.month, dob_date.day))
            
            if age < 13:
                return False, "User must be at least 13 years old"
            
            if age > 120:
                return False, "Invalid date of birth"
            
            return True, ""
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"

    @staticmethod
    def validate_user_data(data: Dict[str, Any]) -> Dict[str, list]:
        """Validate complete user data"""
        errors = {}
        
        # Email validation
        if 'email' in data:
            valid, msg = UserValidator.validate_email(data['email'])
            if not valid:
                errors['email'] = [msg]
        
        # Phone validation
        if 'phone' in data:
            valid, msg = UserValidator.validate_phone(data['phone'])
            if not valid:
                errors['phone'] = [msg]
        
        # Name validation
        if 'first_name' in data:
            valid, msg = UserValidator.validate_name(data['first_name'], "First name")
            if not valid:
                errors['first_name'] = [msg]
        
        if 'last_name' in data:
            valid, msg = UserValidator.validate_name(data['last_name'], "Last name")
            if not valid:
                errors['last_name'] = [msg]
        
        # Date of birth
        if 'date_of_birth' in data:
            valid, msg = UserValidator.validate_date_of_birth(data['date_of_birth'])
            if not valid:
                errors['date_of_birth'] = [msg]
        
        return errors

    @staticmethod
    def validate_profile_data(data: Dict[str, Any]) -> Dict[str, list]:
        """Validate profile update data"""
        errors = {}
        
        # Bio length
        if 'bio' in data and len(data['bio']) > 500:
            errors['bio'] = ["Bio must be less than 500 characters"]
        
        # Location
        if 'location' in data and len(data['location']) > 100:
            errors['location'] = ["Location must be less than 100 characters"]
        
        # Occupation
        if 'occupation' in data and len(data['occupation']) > 100:
            errors['occupation'] = ["Occupation must be less than 100 characters"]
        
        # Emergency contact phone
        if 'emergency_contact_phone' in data and data['emergency_contact_phone']:
            valid, msg = UserValidator.validate_phone(data['emergency_contact_phone'])
            if not valid:
                errors['emergency_contact_phone'] = [msg]
        
        return errors