#!/usr/bin/env python
"""
Celery worker entry point
"""
import os
from app import create_app
from app.tasks.celery_app import celery

app = create_app(os.getenv('FLASK_ENV', 'dev'))

if __name__ == '__main__':
    celery.worker_main()