"""
Custom Validator - Miscellaneous validation utilities
"""
import re
from datetime import datetime
from typing import Dict, Any, Tuple, List

class CustomValidator:
    """Custom validation utilities"""

    @staticmethod
    def validate_phone_number(phone: str, country: str = 'KE') -> Tuple[bool, str]:
        """Validate phone number with country code"""
        if not phone:
            return False, "Phone number is required"
        
        # Remove any non-digit characters
        phone_digits = re.sub(r'\D', '', phone)
        
        if country == 'KE':
            # Kenyan format: 07XXXXXXXX or 2547XXXXXXXX
            if len(phone_digits) == 9 and phone_digits.startswith('7'):
                return True, "254" + phone_digits
            elif len(phone_digits) == 10 and phone_digits.startswith('07'):
                return True, "254" + phone_digits[1:]
            elif len(phone_digits) == 12 and phone_digits.startswith('254'):
                return True, phone_digits
            elif len(phone_digits) == 13 and phone_digits.startswith('254'):
                return True, phone_digits
        
        return False, "Invalid phone number format"

    @staticmethod
    def validate_date_range(start_date: str, end_date: str) -> Tuple[bool, str]:
        """Validate date range"""
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            
            if start > end:
                return False, "Start date must be before end date"
            
            # Check if range is too large (max 1 year)
            if (end - start).days > 365:
                return False, "Date range cannot exceed 365 days"
            
            return True, ""
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"

    @staticmethod
    def validate_pagination(page: int, per_page: int) -> Tuple[int, int]:
        """Validate and sanitize pagination parameters"""
        page = max(1, page)
        per_page = max(1, min(100, per_page))
        return page, per_page

    @staticmethod
    def validate_json_schema(data: Dict[str, Any], required_fields: List[str]) -> Tuple[bool, List[str]]:
        """Validate required fields in JSON data"""
        missing = [field for field in required_fields if field not in data]
        return len(missing) == 0, missing

    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format"""
        if not url:
            return True
        
        pattern = r'^https?:\/\/(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&\/=]*)$'
        return bool(re.match(pattern, url))

    @staticmethod
    def validate_uuid(uuid_str: str) -> bool:
        """Validate UUID format"""
        pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        return bool(re.match(pattern, uuid_str.lower()))

    @staticmethod
    def sanitize_input(text: str, max_length: int = None) -> str:
        """Sanitize user input"""
        if not text:
            return ""
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Truncate if needed
        if max_length and len(text) > max_length:
            text = text[:max_length] + '...'
        
        return text

    @staticmethod
    def validate_rating(rating: int) -> Tuple[bool, str]:
        """Validate rating value (1-5)"""
        if rating is None:
            return True, ""
        
        if not isinstance(rating, int):
            return False, "Rating must be an integer"
        
        if rating < 1 or rating > 5:
            return False, "Rating must be between 1 and 5"
        
        return True, ""

    @staticmethod
    def validate_percentage(value: float) -> Tuple[bool, str]:
        """Validate percentage value (0-100)"""
        if value is None:
            return True, ""
        
        try:
            val = float(value)
            if 0 <= val <= 100:
                return True, ""
            return False, "Value must be between 0 and 100"
        except ValueError:
            return False, "Invalid numeric value"

    @staticmethod
    def validate_ip_address(ip: str) -> bool:
        """Validate IP address"""
        if not ip:
            return True
        
        # IPv4
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ipv4_pattern, ip):
            parts = ip.split('.')
            return all(0 <= int(p) <= 255 for p in parts)
        
        # IPv6 (simplified)
        ipv6_pattern = r'^([0-9a-f]{1,4}:){7}[0-9a-f]{1,4}$'
        return bool(re.match(ipv6_pattern, ip.lower()))