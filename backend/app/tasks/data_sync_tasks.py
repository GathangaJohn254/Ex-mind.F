"""
Data Sync Tasks - Background data synchronization
"""
from datetime import datetime, timedelta
from app.tasks.celery_app import celery
from app.extensions import db
from app.models.user import User
from app.models.mpesa_transaction import MpesaTransaction
from app.models.donation import Donation
from app.utils.logger import get_logger
from app.constants.payment_status import PaymentStatus

logger = get_logger(__name__)

@celery.task(name='app.tasks.data_sync_tasks.sync_mpesa_transactions')
def sync_mpesa_transactions():
    """Sync pending M-Pesa transactions with Safaricom"""
    from app.services.mpesa_service import MpesaService
    
    service = MpesaService()
    
    # Get pending transactions older than 30 minutes
    cutoff = datetime.utcnow() - timedelta(minutes=30)
    
    pending = MpesaTransaction.query.filter(
        MpesaTransaction.status == 'PENDING',
        MpesaTransaction.created_at < cutoff
    ).limit(100).all()
    
    synced = 0
    for transaction in pending:
        result = service.query_status(transaction.checkout_request_id)
        if result.get('success'):
            synced += 1
    
    return {'synced': synced, 'total': len(pending)}

@celery.task(name='app.tasks.data_sync_tasks.sync_donation_receipts')
def sync_donation_receipts():
    """Sync and send pending donation receipts"""
    from app.services.payment_service import PaymentService
    
    service = PaymentService()
    
    # Get completed donations without receipts
    donations = Donation.query.filter(
        Donation.payment_status == PaymentStatus.COMPLETED,
        Donation.receipt_sent == False,
        Donation.receipt_number.isnot(None)
    ).limit(100).all()
    
    processed = 0
    for donation in donations:
        try:
            service.generate_and_send_receipt(donation)
            processed += 1
        except Exception as e:
            logger.error(f"Failed to sync receipt for donation {donation.donation_id}: {str(e)}")
    
    return {'receipts_sent': processed, 'total': len(donations)}

@celery.task(name='app.tasks.data_sync_tasks.sync_user_activity')
def sync_user_activity():
    """Sync user activity data for analytics"""
    from app.models.audit_log import AuditLog
    
    # Archive old audit logs
    cutoff = datetime.utcnow() - timedelta(days=90)
    
    old_logs = AuditLog.query.filter(
        AuditLog.created_at < cutoff
    ).limit(1000).all()
    
    archived_count = 0
    for log in old_logs:
        # Could archive to separate table or file
        db.session.delete(log)
        archived_count += 1
    
    db.session.commit()
    
    return {'archived': archived_count}

@celery.task(name='app.tasks.data_sync_tasks.sync_volunteer_status')
def sync_volunteer_status():
    """Sync volunteer online status based on last activity"""
    from app.models.volunteer import Volunteer
    
    # Mark volunteers as offline if inactive for > 30 minutes
    cutoff = datetime.utcnow() - timedelta(minutes=30)
    
    inactive_volunteers = Volunteer.query.filter(
        Volunteer.is_online == True,
        Volunteer.last_active < cutoff
    ).all()
    
    for volunteer in inactive_volunteers:
        volunteer.go_offline()
    
    return {'marked_offline': len(inactive_volunteers)}

@celery.task(name='app.tasks.data_sync_tasks.backup_database')
def backup_database():
    """Create database backup"""
    import subprocess
    import os
    from flask import current_app
    
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    backup_dir = current_app.config.get('BACKUP_DIR', 'backups')
    os.makedirs(backup_dir, exist_ok=True)
    
    backup_file = os.path.join(backup_dir, f"exmind_backup_{timestamp}.sql")
    
    # Get database URL
    db_url = current_app.config.get('SQLALCHEMY_DATABASE_URI')
    
    if 'postgresql' in db_url:
        # Parse connection string (simplified)
        import re
        match = re.search(r'postgresql://([^:]+):([^@]+)@([^:/]+):?(\d+)?/(.+)', db_url)
        if match:
            user, password, host, port, dbname = match.groups()
            port = port or '5432'
            
            env = os.environ.copy()
            env['PGPASSWORD'] = password
            
            cmd = ['pg_dump', '-h', host, '-p', port, '-U', user, '-d', dbname, '-f', backup_file]
            subprocess.run(cmd, env=env, check=True)
            
            # Keep only last 30 backups
            backups = sorted([f for f in os.listdir(backup_dir) if f.startswith('exmind_backup_')])
            while len(backups) > 30:
                os.remove(os.path.join(backup_dir, backups.pop(0)))
    
    return {'backup_file': backup_file, 'timestamp': timestamp}

@celery.task(name='app.tasks.data_sync_tasks.cleanup_expired_data')
def cleanup_expired_data():
    """Clean up expired data"""
    from app.models.session import Session
    from app.models.token_blacklist import TokenBlacklist
    
    # Clean up expired sessions
    expired_sessions = Session.query.filter(
        Session.expires_at < datetime.utcnow()
    ).all()
    
    for session in expired_sessions:
        db.session.delete(session)
    
    # Clean up expired blacklisted tokens
    cutoff = datetime.utcnow() - timedelta(days=7)
    expired_tokens = TokenBlacklist.query.filter(
        TokenBlacklist.blacklisted_at < cutoff
    ).all()
    
    for token in expired_tokens:
        db.session.delete(token)
    
    db.session.commit()
    
    return {
        'sessions_cleaned': len(expired_sessions),
        'tokens_cleaned': len(expired_tokens)
    }