"""
Database Restore Script
"""
import os
import sys
import subprocess
import argparse
import gzip
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.utils.logger import get_logger

logger = get_logger(__name__)

def restore_database(backup_file):
    """Restore database from backup"""
    app = create_app('prod')
    with app.app_context():
        db_url = app.config.get('SQLALCHEMY_DATABASE_URI', '')
        
        if not os.path.exists(backup_file):
            logger.error(f"Backup file not found: {backup_file}")
            return False
        
        try:
            # Decompress if gzipped
            if backup_file.endswith('.gz'):
                temp_file = backup_file.replace('.gz', '')
                with gzip.open(backup_file, 'rb') as f_in:
                    with open(temp_file, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                backup_file = temp_file
            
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
                    
                    # Run pg_restore
                    cmd = [
                        'pg_restore',
                        '-h', host,
                        '-p', port,
                        '-U', user,
                        '-d', dbname,
                        '-c',  # Clean (drop) objects before creating
                        '-v',  # Verbose
                        backup_file
                    ]
                    
                    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
                    
                    if result.returncode != 0:
                        logger.error(f"pg_restore failed: {result.stderr}")
                        return False
                    
                    logger.info(f"Database restored from: {backup_file}")
                    
                    # Clean up temp file if it was decompressed
                    if backup_file.endswith('.sql') and os.path.exists(backup_file):
                        os.remove(backup_file)
                    
                    return True
            
            else:
                logger.warning("Unsupported database type for restore")
                return False
                
        except Exception as e:
            logger.error(f"Database restore failed: {str(e)}")
            return False

def list_backups():
    """List available backups"""
    app = create_app('prod')
    with app.app_context():
        backup_dir = app.config.get('BACKUP_DIR', 'backups')
        
        if not os.path.exists(backup_dir):
            print("No backups directory found")
            return []
        
        backups = [f for f in os.listdir(backup_dir) if f.endswith('.sql.gz')]
        backups.sort(reverse=True)
        
        return backups

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Database restore tool')
    parser.add_argument('--file', '-f', help='Backup file to restore')
    parser.add_argument('--list', action='store_true', help='List available backups')
    args = parser.parse_args()
    
    if args.list:
        backups = list_backups()
        print("\nAvailable backups:")
        print("-" * 60)
        for backup in backups:
            print(f"  {backup}")
    
    elif args.file:
        print(f"Restoring from: {args.file}")
        if restore_database(args.file):
            print("Restore completed successfully")
        else:
            print("Restore failed")
    
    else:
        # Show latest backup
        backups = list_backups()
        if backups:
            print(f"Latest backup: {backups[0]}")
            response = input("Restore from this backup? (y/n): ")
            if response.lower() == 'y':
                backup_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                backup_path = os.path.join(backup_dir, 'backups', backups[0])
                if restore_database(backup_path):
                    print("Restore completed successfully")
                else:
                    print("Restore failed")
        else:
            print("No backups found")