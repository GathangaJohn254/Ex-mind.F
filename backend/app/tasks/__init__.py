"""
Celery tasks initialization
"""
from app.tasks.celery_app import celery
from app.tasks.notification_tasks import *
from app.tasks.analytics_tasks import *
from app.tasks.report_tasks import *
from app.tasks.cleanup_tasks import *
from app.tasks.email_tasks import *
from app.tasks.backup_tasks import *
from app.tasks.payment_verification_tasks import *
from app.tasks.reminder_tasks import *
from app.tasks.data_sync_tasks import *

__all__ = ['celery']