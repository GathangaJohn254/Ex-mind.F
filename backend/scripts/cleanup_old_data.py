"""
Cleanup Old Data Script - Remove expired or unnecessary data
"""
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models.conversation import Conversation
from app.models.notification import Notification
from app.models.audit_log import AuditLog
from app.models.mpesa_transaction import MpesaTransaction
from app.models.crisis_alert import CrisisAlert
from app.models.token_blacklist import TokenBlacklist
from app.utils.logger import get_logger

logger = get_logger(__name__)

def cleanup_old_conversations(days=30):
    """Clean up old conversations"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    old_conversations = Conversation.query.filter(
        Conversation.ended_at < cutoff,
        Conversation.status == 'closed'
    ).all()
    
    count = len(old_conversations)
    for conv in old_conversations:
        db.session.delete(conv)
    
    db.session.commit()
    logger.info(f"Cleaned up {count} old conversations")
    return count

def cleanup_old_notifications(days=30):
    """Clean up old read notifications"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    old_notifications = Notification.query.filter(
        Notification.read == True,
        Notification.created_at < cutoff
    ).all()
    
    count = len(old_notifications)
    for notif in old_notifications:
        db.session.delete(notif)
    
    db.session.commit()
    logger.info(f"Cleaned up {count} old notifications")
    return count

def cleanup_audit_logs(days=90):
    """Clean up old audit logs"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    old_logs = AuditLog.query.filter(
        AuditLog.created_at < cutoff
    ).all()
    
    count = len(old_logs)
    for log in old_logs:
        db.session.delete(log)
    
    db.session.commit()
    logger.info(f"Cleaned up {count} old audit logs")
    return count

def cleanup_pending_transactions(minutes=30):
    """Clean up stale pending M-Pesa transactions"""
    cutoff = datetime.utcnow() - timedelta(minutes=minutes)
    
    stale_transactions = MpesaTransaction.query.filter(
        MpesaTransaction.status == 'PENDING',
        MpesaTransaction.created_at < cutoff
    ).all()
    
    count = len(stale_transactions)
    for transaction in stale_transactions:
        transaction.status = 'EXPIRED'
        transaction.result_desc = 'Transaction timed out'
    
    db.session.commit()
    logger.info(f"Cleaned up {count} stale transactions")
    return count

def cleanup_resolved_crises(days=60):
    """Archive resolved crisis alerts"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    old_crises = CrisisAlert.query.filter(
        CrisisAlert.resolved == True,
        CrisisAlert.resolved_at < cutoff
    ).all()
    
    count = len(old_crises)
    for crisis in old_crises:
        if 'archived' not in crisis.metadata:
            crisis.metadata['archived'] = True
            crisis.metadata['archived_at'] = datetime.utcnow().isoformat()
    
    db.session.commit()
    logger.info(f"Archived {count} old crisis alerts")
    return count

def cleanup_expired_tokens(days=7):
    """Clean up expired blacklisted tokens"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    expired_tokens = TokenBlacklist.query.filter(
        TokenBlacklist.blacklisted_at < cutoff
    ).all()
    
    count = len(expired_tokens)
    for token in expired_tokens:
        db.session.delete(token)
    
    db.session.commit()
    logger.info(f"Cleaned up {count} expired tokens")
    return count

def run_all_cleanups():
    """Run all cleanup operations"""
    with create_app().app_context():
        logger.info("Starting cleanup operations...")
        
        results = {
            'conversations': cleanup_old_conversations(),
            'notifications': cleanup_old_notifications(),
            'audit_logs': cleanup_audit_logs(),
            'pending_transactions': cleanup_pending_transactions(),
            'resolved_crises': cleanup_resolved_crises(),
            'expired_tokens': cleanup_expired_tokens()
        }
        
        logger.info("Cleanup completed!")
        
        print("\nCleanup Results:")
        print("-" * 40)
        for key, value in results.items():
            print(f"  {key}: {value} items cleaned")
        
        return results

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Cleanup old data')
    parser.add_argument('--all', action='store_true', help='Run all cleanups')
    parser.add_argument('--conversations', type=int, help='Days to keep conversations')
    parser.add_argument('--notifications', type=int, help='Days to keep notifications')
    parser.add_argument('--audit', type=int, help='Days to keep audit logs')
    parser.add_argument('--transactions', type=int, help='Minutes for pending transactions')
    
    args = parser.parse_args()
    
    with create_app().app_context():
        if args.all:
            run_all_cleanups()
        else:
            if args.conversations:
                count = cleanup_old_conversations(args.conversations)
                print(f"Cleaned up {count} old conversations")
            if args.notifications:
                count = cleanup_old_notifications(args.notifications)
                print(f"Cleaned up {count} old notifications")
            if args.audit:
                count = cleanup_audit_logs(args.audit)
                print(f"Cleaned up {count} audit logs")
            if args.transactions:
                count = cleanup_pending_transactions(args.transactions)
                print(f"Cleaned up {count} pending transactions")