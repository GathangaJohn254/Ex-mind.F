"""
Database Backup Script
"""
import os
import sys
import subprocess
import datetime
import gzip
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.utils.logger import get_logger

logger = get_logger(__name__)

def backup_database():
    """Create database backup"""
    app = create_app('prod')
    with app.app_context():
        db_url = app.config.get('SQLALCHEMY_DATABASE_URI', '')
        backup_dir = app.config.get('BACKUP_DIR', 'backups')
        
        # Create backup directory
        Path(backup_dir).mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(backup_dir, f"exmind_backup_{timestamp}.sql")
        
        try:
            if 'postgresql' in db_url:
                # Parse connection string
                import re
                match = re.search(r'postgresql://([^:]+):([^@]+)@([^:/]+):?(\d+)?/(.+)', db_url)
                if match:
                    user, password, host, port, dbname = match.groups()
                    port = port or '5432'
                    
                    # Set environment variable for password
                    env = os.environ.copy()
                    env['PGPASSWORD'] = password
                    
                    # Run pg_dump
                    cmd = [
                        'pg_dump',
                        '-h', host,
                        '-p', port,
                        '-U', user,
                        '-d', dbname,
                        '-f', backup_file,
                        '-F', 'c',  # Custom format
                        '-v'  # Verbose
                    ]
                    
                    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
                    
                    if result.returncode != 0:
                        logger.error(f"pg_dump failed: {result.stderr}")
                        return False
                    
                    # Compress backup
                    compressed_file = f"{backup_file}.gz"
                    with open(backup_file, 'rb') as f_in:
                        with gzip.open(compressed_file, 'wb') as f_out:
                            f_out.write(f_in.read())
                    
                    # Remove uncompressed file
                    os.remove(backup_file)
                    
                    logger.info(f"Database backup created: {compressed_file}")
                    
                    # Clean up old backups (keep last 30)
                    cleanup_old_backups(backup_dir, 30)
                    
                    return True
            
            else:
                logger.warning("Unsupported database type for backup")
                return False
                
        except Exception as e:
            logger.error(f"Database backup failed: {str(e)}")
            return False

def cleanup_old_backups(backup_dir, keep_count):
    """Clean up old backup files"""
    try:
        import glob
        
        # Get all backup files
        backup_files = glob.glob(os.path.join(backup_dir, 'exmind_backup_*.sql.gz'))
        
        # Sort by modification time (oldest first)
        backup_files.sort(key=os.path.getmtime)
        
        # Remove oldest files if we have more than keep_count
        while len(backup_files) > keep_count:
            file_to_remove = backup_files.pop(0)
            os.remove(file_to_remove)
            logger.info(f"Removed old backup: {file_to_remove}")
            
    except Exception as e:
        logger.error(f"Failed to cleanup old backups: {str(e)}")

def list_backups():
    """List available backups"""
    app = create_app('prod')
    with app.app_context():
        backup_dir = app.config.get('BACKUP_DIR', 'backups')
        
        if not os.path.exists(backup_dir):
            print("No backups directory found")
            return
        
        backups = [f for f in os.listdir(backup_dir) if f.endswith('.sql.gz')]
        backups.sort(reverse=True)
        
        print("\nAvailable backups:")
        print("-" * 60)
        for backup in backups:
            filepath = os.path.join(backup_dir, backup)
            size = os.path.getsize(filepath) / (1024 * 1024)
            modified = datetime.datetime.fromtimestamp(os.path.getmtime(filepath))
            print(f"  {backup} - {size:.2f} MB - {modified.strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Database backup tool')
    parser.add_argument('--list', action='store_true', help='List available backups')
    args = parser.parse_args()
    
    if args.list:
        list_backups()
    else:
        if backup_database():
            print("Backup completed successfully")
        else:
            print("Backup failed")