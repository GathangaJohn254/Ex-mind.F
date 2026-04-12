"""
Helper Utilities - General helper functions
"""
import random
import string
import json
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Union
import hashlib

from app.utils.logger import get_logger

logger = get_logger(__name__)

class Helpers:
    """General helper functions"""

    @staticmethod
    def generate_random_string(length: int = 16, include_digits: bool = True) -> str:
        """Generate random string"""
        chars = string.ascii_letters
        if include_digits:
            chars += string.digits
        return ''.join(random.choice(chars) for _ in range(length))

    @staticmethod
    def generate_otp(length: int = 6) -> str:
        """Generate numeric OTP"""
        return ''.join(str(random.randint(0, 9)) for _ in range(length))

    @staticmethod
    def generate_uuid() -> str:
        """Generate UUID"""
        return str(uuid.uuid4())

    @staticmethod
    def generate_reference(prefix: str = 'REF') -> str:
        """Generate reference number"""
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_part = Helpers.generate_random_string(6, True)
        return f"{prefix}{timestamp}{random_part}"

    @staticmethod
    def hash_string(text: str) -> str:
        """Hash a string using SHA256"""
        return hashlib.sha256(text.encode()).hexdigest()

    @staticmethod
    def truncate(text: str, length: int = 100, suffix: str = '...') -> str:
        """Truncate text to specified length"""
        if not text:
            return ""
        
        if len(text) <= length:
            return text
        
        truncated = text[:length].rsplit(' ', 1)[0]
        return truncated + suffix

    @staticmethod
    def safe_json_parse(data: str) -> Union[Dict, List, None]:
        """Safely parse JSON string"""
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return None

    @staticmethod
    def safe_json_dumps(data: Any) -> str:
        """Safely convert to JSON string"""
        try:
            return json.dumps(data, default=str)
        except Exception:
            return "{}"

    @staticmethod
    def merge_dicts(dict1: Dict, dict2: Dict, deep: bool = True) -> Dict:
        """Merge two dictionaries"""
        result = dict1.copy()
        
        if deep:
            for key, value in dict2.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = Helpers.merge_dicts(result[key], value, deep)
                else:
                    result[key] = value
        else:
            result.update(dict2)
        
        return result

    @staticmethod
    def get_nested_value(data: Dict, path: str, default: Any = None) -> Any:
        """Get nested dictionary value using dot notation"""
        keys = path.split('.')
        value = data
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value

    @staticmethod
    def set_nested_value(data: Dict, path: str, value: Any) -> Dict:
        """Set nested dictionary value using dot notation"""
        keys = path.split('.')
        current = data
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
        return data

    @staticmethod
    def chunk_list(lst: List, chunk_size: int) -> List[List]:
        """Split list into chunks"""
        return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

    @staticmethod
    def unique_list(lst: List) -> List:
        """Get unique items from list while preserving order"""
        seen = set()
        return [x for x in lst if not (x in seen or seen.add(x))]

    @staticmethod
    def format_currency(amount: float, currency: str = 'KES') -> str:
        """Format currency amount"""
        if currency == 'KES':
            return f"KES {amount:,.2f}"
        return f"{currency} {amount:,.2f}"

    @staticmethod
    def format_percentage(value: float, decimals: int = 1) -> str:
        """Format percentage"""
        return f"{value:.{decimals}f}%"

    @staticmethod
    def format_duration(seconds: int) -> str:
        """Format duration in seconds to human readable"""
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            minutes = seconds // 60
            return f"{minutes}m"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours}h {minutes}m"

    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def is_valid_phone(phone: str, country: str = 'KE') -> bool:
        """Validate phone number format"""
        import re
        if country == 'KE':
            pattern = r'^(?:0|\+?254)7\d{8}$'
        else:
            pattern = r'^\+?[1-9]\d{1,14}$'
        return bool(re.match(pattern, phone))

    @staticmethod
    def get_weekday_name(date: datetime, language: str = 'en') -> str:
        """Get weekday name"""
        days_en = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        days_sw = ['Jumatatu', 'Jumanne', 'Jumatano', 'Alhamisi', 'Ijumaa', 'Jumamosi', 'Jumapili']
        
        weekday = date.weekday()
        if language == 'sw':
            return days_sw[weekday]
        return days_en[weekday]

    @staticmethod
    def get_month_name(date: datetime, language: str = 'en') -> str:
        """Get month name"""
        months_en = ['January', 'February', 'March', 'April', 'May', 'June',
                     'July', 'August', 'September', 'October', 'November', 'December']
        months_sw = ['Januari', 'Februari', 'Machi', 'Aprili', 'Mei', 'Juni',
                     'Julai', 'Agosti', 'Septemba', 'Oktoba', 'Novemba', 'Desemba']
        
        month = date.month - 1
        if language == 'sw':
            return months_sw[month]
        return months_en[month]

    @staticmethod
    def mask_email(email: str) -> str:
        """Mask email address"""
        if not email or '@' not in email:
            return email
        
        local, domain = email.split('@')
        if len(local) <= 2:
            masked_local = local[0] + '*' * (len(local) - 1)
        else:
            masked_local = local[0] + '*' * (len(local) - 2) + local[-1]
        
        return f"{masked_local}@{domain}"

    @staticmethod
    def mask_phone(phone: str) -> str:
        """Mask phone number"""
        if not phone:
            return phone
        
        if len(phone) <= 4:
            return '*' * len(phone)
        
        # Show last 4 digits
        return '*' * (len(phone) - 4) + phone[-4:]

    @staticmethod
    def camel_to_snake(name: str) -> str:
        """Convert camelCase to snake_case"""
        import re
        name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()

    @staticmethod
    def snake_to_camel(name: str) -> str:
        """Convert snake_case to camelCase"""
        parts = name.split('_')
        return parts[0] + ''.join(word.capitalize() for word in parts[1:])