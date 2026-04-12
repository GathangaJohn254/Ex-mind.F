"""
String Utilities
"""
import re
import unicodedata
from typing import List

class StringUtils:
    """Helper functions for string manipulation"""

    @staticmethod
    def slugify(text: str) -> str:
        """Convert text to URL-friendly slug"""
        # Normalize unicode
        text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
        
        # Convert to lowercase
        text = text.lower()
        
        # Replace spaces with hyphens
        text = re.sub(r'[\s]+', '-', text)
        
        # Remove special characters
        text = re.sub(r'[^\w\-]', '', text)
        
        # Remove multiple hyphens
        text = re.sub(r'\-+', '-', text)
        
        return text.strip('-')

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
    def extract_emails(text: str) -> List[str]:
        """Extract email addresses from text"""
        pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        return re.findall(pattern, text)

    @staticmethod
    def extract_phone_numbers(text: str) -> List[str]:
        """Extract phone numbers from text"""
        # Kenyan phone numbers
        pattern = r'(?:\+?254|0)[7]\d{8}'
        return re.findall(pattern, text)

    @staticmethod
    def extract_urls(text: str) -> List[str]:
        """Extract URLs from text"""
        pattern = r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+(?:/[-\w%!$&\'()*+,;=:@/]?)*'
        return re.findall(pattern, text)

    @staticmethod
    def remove_emoji(text: str) -> str:
        """Remove emoji characters from text"""
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map symbols
            u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            "]+", flags=re.UNICODE
        )
        return emoji_pattern.sub(r'', text)

    @staticmethod
    def capitalize_words(text: str) -> str:
        """Capitalize first letter of each word"""
        return ' '.join(word.capitalize() for word in text.split())

    @staticmethod
    def camel_to_snake(name: str) -> str:
        """Convert camelCase to snake_case"""
        name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()

    @staticmethod
    def snake_to_camel(name: str) -> str:
        """Convert snake_case to camelCase"""
        parts = name.split('_')
        return parts[0] + ''.join(word.capitalize() for word in parts[1:])

    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

    @staticmethod
    def is_valid_phone(phone: str, country: str = 'KE') -> bool:
        """Validate phone number format"""
        if country == 'KE':
            pattern = r'^(?:0|\+?254)7\d{8}$'
        else:
            pattern = r'^\+?[1-9]\d{1,14}$'
        return bool(re.match(pattern, phone))