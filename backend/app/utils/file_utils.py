"""
File Utilities - File handling helpers
"""
import os
import uuid
import hashlib
import mimetypes
from datetime import datetime
from werkzeug.utils import secure_filename
from typing import Tuple, List, Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)

class FileUtils:
    """Helper functions for file operations"""

    ALLOWED_EXTENSIONS = {
        'image': {'png', 'jpg', 'jpeg', 'gif', 'webp', 'svg'},
        'document': {'pdf', 'doc', 'docx', 'txt', 'rtf', 'odt'},
        'audio': {'mp3', 'wav', 'm4a', 'ogg', 'flac'},
        'video': {'mp4', 'webm', 'avi', 'mov', 'mkv'}
    }

    MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

    @classmethod
    def get_file_extension(cls, filename: str) -> str:
        """Get file extension"""
        return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

    @classmethod
    def is_allowed_file(cls, filename: str, category: str = None) -> bool:
        """Check if file type is allowed"""
        ext = cls.get_file_extension(filename)
        
        if category:
            return ext in cls.ALLOWED_EXTENSIONS.get(category, set())
        
        # Check all categories
        for extensions in cls.ALLOWED_EXTENSIONS.values():
            if ext in extensions:
                return True
        return False

    @classmethod
    def get_file_category(cls, filename: str) -> Optional[str]:
        """Get file category based on extension"""
        ext = cls.get_file_extension(filename)
        for category, extensions in cls.ALLOWED_EXTENSIONS.items():
            if ext in extensions:
                return category
        return None

    @classmethod
    def generate_filename(cls, original_filename: str, prefix: str = '') -> str:
        """Generate unique filename"""
        ext = cls.get_file_extension(original_filename)
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        
        if prefix:
            filename = f"{prefix}_{timestamp}_{unique_id}.{ext}"
        else:
            filename = f"{timestamp}_{unique_id}.{ext}
        
        return secure_filename(filename)

    @classmethod
    def get_file_size(cls, filepath: str) -> int:
        """Get file size in bytes"""
        try:
            return os.path.getsize(filepath)
        except Exception:
            return 0

    @classmethod
    def get_mime_type(cls, filename: str) -> str:
        """Get MIME type of file"""
        mime_type, _ = mimetypes.guess_type(filename)
        return mime_type or 'application/octet-stream'

    @classmethod
    def calculate_checksum(cls, filepath: str) -> str:
        """Calculate MD5 checksum of file"""
        try:
            hash_md5 = hashlib.md5()
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception:
            return ""

    @classmethod
    def ensure_directory(cls, directory: str) -> bool:
        """Ensure directory exists"""
        try:
            os.makedirs(directory, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"Failed to create directory {directory}: {str(e)}")
            return False

    @classmethod
    def delete_file(cls, filepath: str) -> bool:
        """Delete file if exists"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Deleted file: {filepath}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete file {filepath}: {str(e)}")
            return False

    @classmethod
    def get_file_info(cls, filepath: str) -> dict:
        """Get file information"""
        try:
            if not os.path.exists(filepath):
                return {}
            
            stat = os.stat(filepath)
            return {
                'filename': os.path.basename(filepath),
                'path': filepath,
                'size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'mime_type': cls.get_mime_type(filepath)
            }
        except Exception as e:
            logger.error(f"Failed to get file info: {str(e)}")
            return {}

    @classmethod
    def validate_file_size(cls, file_size: int, max_size: int = MAX_FILE_SIZE) -> Tuple[bool, str]:
        """Validate file size"""
        if file_size > max_size:
            return False, f"File size exceeds {max_size // (1024 * 1024)}MB limit"
        return True, ""

    @classmethod
    def validate_file(cls, filename: str, file_size: int, category: str = None) -> Tuple[bool, str]:
        """Validate file (extension and size)"""
        if not filename:
            return False, "No file provided"
        
        if not cls.is_allowed_file(filename, category):
            ext = cls.get_file_extension(filename)
            return False, f"File type .{ext} is not allowed"
        
        valid, msg = cls.validate_file_size(file_size)
        if not valid:
            return False, msg
        
        return True, ""