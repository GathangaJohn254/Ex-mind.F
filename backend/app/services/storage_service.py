"""
Storage Service - File upload and management
"""
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import current_app

from app.utils.logger import get_logger

logger = get_logger(__name__)

class StorageService:
    """Service for file storage operations"""

    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'mp3', 'mp4', 'wav', 'txt', 'csv'}

    def __init__(self):
        self.upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
        self.max_size = current_app.config.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)

    def allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in self.ALLOWED_EXTENSIONS

    def save_file(self, file, user_id: int, category: str = 'general') -> dict:
        """
        Save uploaded file
        Returns: {
            'success': bool,
            'filename': str,
            'filepath': str,
            'url': str,
            'size': int
        }
        """
        try:
            if not file:
                return {'success': False, 'error': 'NO_FILE', 'message': 'No file provided'}

            # Check file size
            file.seek(0, 2)
            size = file.tell()
            file.seek(0)

            if size > self.max_size:
                return {'success': False, 'error': 'FILE_TOO_LARGE', 'message': f'File too large. Max {self.max_size / 1024 / 1024}MB'}

            # Check extension
            if not self.allowed_file(file.filename):
                return {'success': False, 'error': 'INVALID_TYPE', 'message': 'File type not allowed'}

            # Generate unique filename
            original_filename = secure_filename(file.filename)
            ext = original_filename.rsplit('.', 1)[1].lower()
            unique_id = str(uuid.uuid4())[:8]
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            new_filename = f"{user_id}_{timestamp}_{unique_id}.{ext}"

            # Create category subdirectory
            category_path = os.path.join(self.upload_folder, category)
            os.makedirs(category_path, exist_ok=True)

            # Save file
            filepath = os.path.join(category_path, new_filename)
            file.save(filepath)

            # Generate URL
            base_url = current_app.config.get('APP_URL', 'http://localhost:5000')
            url = f"{base_url}/uploads/{category}/{new_filename}"

            logger.info(f"File saved: {filepath}")

            return {
                'success': True,
                'filename': new_filename,
                'original_name': original_filename,
                'filepath': filepath,
                'url': url,
                'size': size,
                'extension': ext,
                'category': category
            }

        except Exception as e:
            logger.error(f"File save error: {str(e)}")
            return {'success': False, 'error': 'SAVE_FAILED', 'message': 'Failed to save file'}

    def delete_file(self, filepath: str) -> bool:
        """Delete a file"""
        try:
            full_path = os.path.join(self.upload_folder, filepath)
            if os.path.exists(full_path):
                os.remove(full_path)
                logger.info(f"File deleted: {full_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"File delete error: {str(e)}")
            return False

    def get_file_info(self, filepath: str) -> dict:
        """Get file information"""
        try:
            full_path = os.path.join(self.upload_folder, filepath)
            if not os.path.exists(full_path):
                return None

            stat = os.stat(full_path)
            return {
                'filename': os.path.basename(full_path),
                'path': full_path,
                'size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
            }
        except Exception as e:
            logger.error(f"File info error: {str(e)}")
            return None

    def upload_profile_picture(self, file, user_id: int) -> dict:
        """Upload profile picture"""
        return self.save_file(file, user_id, 'profile_pics')

    def upload_journal_attachment(self, file, user_id: int) -> dict:
        """Upload journal attachment"""
        return self.save_file(file, user_id, 'journal_attachments')

    def upload_report(self, file, user_id: int) -> dict:
        """Upload report file"""
        return self.save_file(file, user_id, 'reports')

    def cleanup_old_files(self, days: int = 30) -> int:
        """Delete files older than specified days"""
        deleted_count = 0
        try:
            cutoff = datetime.utcnow().timestamp() - (days * 24 * 60 * 60)

            for root, dirs, files in os.walk(self.upload_folder):
                for filename in files:
                    filepath = os.path.join(root, filename)
                    if os.path.getctime(filepath) < cutoff:
                        os.remove(filepath)
                        deleted_count += 1

            logger.info(f"Cleaned up {deleted_count} old files")
            return deleted_count

        except Exception as e:
            logger.error(f"Cleanup error: {str(e)}")
            return deleted_count