"""
Security Utilities
"""
import secrets
import hashlib
import hmac
from functools import wraps
from flask import request, jsonify

class SecurityUtils:
    """Security helper functions"""

    @staticmethod
    def generate_token(length: int = 32) -> str:
        """Generate secure random token"""
        return secrets.token_urlsafe(length)

    @staticmethod
    def generate_otp(length: int = 6) -> str:
        """Generate numeric OTP"""
        return ''.join(str(secrets.randbelow(10)) for _ in range(length))

    @staticmethod
    def hash_token(token: str) -> str:
        """Hash token for storage"""
        return hashlib.sha256(token.encode()).hexdigest()

    @staticmethod
    def verify_token(token: str, hashed: str) -> bool:
        """Verify token against hash"""
        return hmac.compare_digest(SecurityUtils.hash_token(token), hashed)

    @staticmethod
    def sanitize_input(text: str, max_length: int = 1000) -> str:
        """Sanitize user input"""
        if not text:
            return ""
        
        # Remove HTML tags
        import re
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Truncate if needed
        if len(text) > max_length:
            text = text[:max_length] + '...'
        
        return text

    @staticmethod
    def validate_ip(ip: str) -> bool:
        """Validate IP address"""
        import re
        # IPv4
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        if re.match(ipv4_pattern, ip):
            parts = ip.split('.')
            return all(0 <= int(p) <= 255 for p in parts)
        
        # IPv6 (simplified)
        ipv6_pattern = r'^([0-9a-f]{1,4}:){7}[0-9a-f]{1,4}$'
        return bool(re.match(ipv6_pattern, ip.lower()))

    @staticmethod
    def get_client_ip() -> str:
        """Get client IP from request"""
        if request.headers.get('X-Forwarded-For'):
            return request.headers.get('X-Forwarded-For').split(',')[0]
        return request.remote_addr

    @staticmethod
    def generate_csrf_token() -> str:
        """Generate CSRF token"""
        return secrets.token_urlsafe(32)

    @staticmethod
    def verify_csrf_token(token: str, session_token: str) -> bool:
        """Verify CSRF token"""
        return hmac.compare_digest(token, session_token)

    @staticmethod
    def mask_email(email: str) -> str:
        """Mask email address"""
        if not email:
            return ""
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
            return ""
        if len(phone) <= 4:
            return '*' * len(phone)
        return phone[:4] + '*' * (len(phone) - 4)