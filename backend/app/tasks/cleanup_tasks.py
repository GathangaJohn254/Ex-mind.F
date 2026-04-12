"""
Cleanup tasks for database maintenance
"""
from datetime import datetime, timedelta
from app.tasks.celery_app import celery
from app.extensions import db
from app.models.conversation import Conversation
from app.models.notification import Notification
from app.models.audit_log import AuditLog
from app.models.mpesa_transaction import MpesaTransaction
from app.models.crisis_alert import CrisisAlert
from app.utils.logger import get_logger

logger = get_logger(__name__)

@celery.task(name='app.tasks.cleanup_tasks.cleanup_expired_sessions')
def cleanup_expired_sessions():
    """Clean up expired sessions and old data"""
    try:
        # Clean up old inactive conversations (older than 30 days)
        cutoff = datetime.utcnow() - timedelta(days=30)
        old_conversations = Conversation.query.filter(
            Conversation.ended_at < cutoff,
            Conversation.status == 'closed'
        ).all()
        
        for conv in old_conversations:
            # Archive or delete
            db.session.delete(conv)
        
        db.session.commit()
        logger.info(f"Cleaned up {len(old_conversations)} old conversations")
        
        return f"Cleaned up {len(old_conversations)} conversations"
        
    except Exception as e:
        logger.error(f"Failed to cleanup expired sessions: {str(e)}")
        raise

@celery.task(name='app.tasks.cleanup_tasks.cleanup_old_notifications')
def cleanup_old_notifications():
    """Clean up old read notifications"""
    try:
        # Delete read notifications older than 30 days
        cutoff = datetime.utcnow() - timedelta(days=30)
        old_notifications = Notification.query.filter(
            Notification.read == True,
            Notification.created_at < cutoff
        ).all()
        
        for notif in old_notifications:
            db.session.delete(notif)
        
        db.session.commit()
        logger.info(f"Cleaned up {len(old_notifications)} old notifications")
        
        return f"Cleaned up {len(old_notifications)} notifications"
        
    except Exception as e:
        logger.error(f"Failed to cleanup old notifications: {str(e)}")
        raise

@celery.task(name='app.tasks.cleanup_tasks.cleanup_audit_logs')
def cleanup_audit_logs():
    """Clean up old audit logs"""
    try:
        # Delete audit logs older than 90 days
        cutoff = datetime.utcnow() - timedelta(days=90)
        old_logs = AuditLog.query.filter(
            AuditLog.created_at < cutoff
        ).all()
        
        for log in old_logs:
            db.session.delete(log)
        
        db.session.commit()
        logger.info(f"Cleaned up {len(old_logs)} old audit logs")
        
        return f"Cleaned up {len(old_logs)} audit logs"
        
    except Exception as e:
        logger.error(f"Failed to cleanup audit logs: {str(e)}")
        raise

@celery.task(name='app.tasks.cleanup_tasks.cleanup_pending_transactions')
def cleanup_pending_transactions():
    """Clean up stale pending M-Pesa transactions"""
    try:
        # Mark pending transactions older than 30 minutes as expired
        cutoff = datetime.utcnow() - timedelta(minutes=30)
        stale_transactions = MpesaTransaction.query.filter(
            MpesaTransaction.status == 'PENDING',
            MpesaTransaction.created_at < cutoff
        ).all()
        
        for transaction in stale_transactions:
            transaction.status = 'EXPIRED'
            transaction.result_desc = 'Transaction timed out'
        
        db.session.commit()
        logger.info(f"Cleaned up {len(stale_transactions)} stale transactions")
        
        return f"Cleaned up {len(stale_transactions)} transactions"
        
    except Exception as e:
        logger.error(f"Failed to cleanup pending transactions: {str(e)}")
        raise

@celery.task(name='app.tasks.cleanup_tasks.cleanup_resolved_crises')
def cleanup_resolved_crises():
    """Archive resolved crisis alerts"""
    try:
        # Archive resolved crises older than 60 days
        cutoff = datetime.utcnow() - timedelta(days=60)
        old_crises = CrisisAlert.query.filter(
            CrisisAlert.resolved == True,
            CrisisAlert.resolved_at < cutoff
        ).all()
        
        # Mark as archived instead of deleting
        for crisis in old_crises:
            crisis.metadata['archived'] = True
            crisis.metadata['archived_at'] = datetime.utcnow().isoformat()
        
        db.session.commit()
        logger.info(f"Archived {len(old_crises)} old crisis alerts")
        
        return f"Archived {len(old_crises)} crisis alerts"
        
    except Exception as e:
        logger.error(f"Failed to cleanup resolved crises: {str(e)}")
        raise