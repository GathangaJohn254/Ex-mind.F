"""
Celery app configuration
"""
from celery import Celery
from app import create_app

# Create Flask app for context
flask_app = create_app('prod')

# Initialize Celery
celery = Celery(
    'ex_mind',
    broker=flask_app.config['CELERY_BROKER_URL'],
    backend=flask_app.config['CELERY_RESULT_BACKEND']
)

celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone=flask_app.config.get('CELERY_TIMEZONE', 'Africa/Nairobi'),
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,
    task_soft_time_limit=25 * 60,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
)

# Auto-discover tasks
celery.autodiscover_tasks(['app.tasks'])

# Configure periodic tasks (beat schedule)
celery.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'app.tasks.reminder_tasks.send_daily_reminders',
        'schedule': 60 * 60,  # Every hour
    },
    'cleanup-expired-sessions': {
        'task': 'app.tasks.cleanup_tasks.cleanup_expired_sessions',
        'schedule': 60 * 60,  # Every hour
    },
    'generate-daily-reports': {
        'task': 'app.tasks.report_tasks.generate_daily_reports',
        'schedule': 60 * 60 * 24,  # Every day
    },
    'backup-database': {
        'task': 'app.tasks.backup_tasks.backup_database',
        'schedule': 60 * 60 * 24,  # Every day
    },
    'verify-pending-transactions': {
        'task': 'app.tasks.payment_verification_tasks.verify_pending_transactions',
        'schedule': 60 * 5,  # Every 5 minutes
    },
    'send-donation-receipts': {
        'task': 'app.tasks.payment_verification_tasks.process_donation_receipts',
        'schedule': 60 * 10,  # Every 10 minutes
    },
    'cleanup-audit-logs': {
        'task': 'app.tasks.cleanup_tasks.cleanup_audit_logs',
        'schedule': 60 * 60 * 24,  # Every day
    },
}