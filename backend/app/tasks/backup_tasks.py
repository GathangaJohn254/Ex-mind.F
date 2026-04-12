"""
Database backup tasks
"""
import os
import subprocess
import tarfile
from datetime import datetime
from app.tasks.celery_app import celery
from app.utils.logger import get_logger
from app.extensions import db

logger = get_logger(__name__)

@celery.task(name='app.tasks.backup_tasks.backup_database')
def backup_database():
    """Create database backup"""
    try:
        from flask import current_app
        
        # Get database URL
        db_url = current_app.config.get('SQLALCHEMY_DATABASE_URI')
        
        # Create backup filename
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        backup_file = f"backup_{timestamp}.sql"
        backup_path = os.path.join('backups', backup_file)
        
        # Create backups directory if it doesn't exist
        os.makedirs('backups', exist_ok=True)
        
        # Use pg_dump if PostgreSQL
        if 'postgresql' in db_url:
            # Parse connection string
            import re
            match = re.search(r'postgresql://([^:]+):([^@]+)@([^:/]+):?(\d+)?/(.+)', db_url)
            if match:
                user, password, host, port, dbname = match.groups()
                port = port or '5432'
                
                # Set PGPASSWORD environment variable
                env = os.environ.copy()
                env['PGPASSWORD'] = password
                
                # Run pg_dump
                cmd = [
                    'pg_dump',
                    '-h', host,
                    '-p', port,
                    '-U', user,
                    '-d', dbname,
                    '-f', backup_path,
                    '-F', 'c'  # Custom format
                ]
                
                result = subprocess.run(cmd, env=env, capture_output=True)
                
                if result.returncode != 0:
                    logger.error(f"pg_dump failed: {result.stderr}")
                    return "Backup failed"
                
                # Compress the backup
                compressed_path = f"{backup_path}.gz"
                with open(backup_path, 'rb') as f_in:
                    import gzip
                    with gzip.open(compressed_path, 'wb') as f_out:
                        f_out.write(f_in.read())
                
                # Remove uncompressed file
                os.remove(backup_path)
                
                # Keep only last 30 backups
                cleanup_old_backups('backups', 30)
                
                logger.info(f"Database backup created: {compressed_path}")
                return f"Backup created: {compressed_path}"
        
        logger.warning("Unsupported database type for backup")
        return "Backup not supported"
        
    except Exception as e:
        logger.error(f"Database backup failed: {str(e)}")
        raise

def cleanup_old_backups(backup_dir, keep_count):
    """Clean up old backup files"""
    try:
        import glob
        
        # Get all backup files
        backup_files = glob.glob(os.path.join(backup_dir, 'backup_*.sql.gz'))
        
        # Sort by modification time (oldest first)
        backup_files.sort(key=os.path.getmtime)
        
        # Remove oldest files if we have more than keep_count
        while len(backup_files) > keep_count:
            file_to_remove = backup_files.pop(0)
            os.remove(file_to_remove)
            logger.info(f"Removed old backup: {file_to_remove}")
            
    except Exception as e:
        logger.error(f"Failed to cleanup old backups: {str(e)}")