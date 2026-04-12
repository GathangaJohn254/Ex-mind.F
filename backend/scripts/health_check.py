"""
Health Check Script - Check system health
"""
import sys
import os
import requests
import redis
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.utils.logger import get_logger

logger = get_logger(__name__)

def check_database():
    """Check database connection"""
    try:
        db.session.execute('SELECT 1')
        return True, "Database is healthy"
    except Exception as e:
        return False, f"Database error: {str(e)}"

def check_redis():
    """Check Redis connection"""
    try:
        app = create_app('prod')
        with app.app_context():
            redis_url = app.config.get('REDIS_URL', 'redis://localhost:6379/0')
            r = redis.from_url(redis_url)
            r.ping()
            return True, "Redis is healthy"
    except Exception as e:
        return False, f"Redis error: {str(e)}"

def check_celery():
    """Check Celery worker status"""
    try:
        from app.tasks.celery_app import celery
        result = celery.control.ping(timeout=1)
        if result:
            return True, f"Celery is healthy ({len(result)} workers)"
        return False, "No Celery workers found"
    except Exception as e:
        return False, f"Celery error: {str(e)}"

def check_disk_space():
    """Check disk space"""
    import shutil
    try:
        usage = shutil.disk_usage('/')
        free_gb = usage.free / (1024 ** 3)
        if free_gb < 1:
            return False, f"Low disk space: {free_gb:.1f} GB free"
        return True, f"Disk space OK ({free_gb:.1f} GB free)"
    except Exception as e:
        return False, f"Disk check error: {str(e)}"

def check_memory():
    """Check memory usage"""
    import psutil
    try:
        memory = psutil.virtual_memory()
        if memory.percent > 90:
            return False, f"High memory usage: {memory.percent}%"
        return True, f"Memory OK ({memory.percent}%)"
    except Exception as e:
        return False, f"Memory check error: {str(e)}"

def check_api_endpoints():
    """Check API endpoints"""
    app = create_app('prod')
    with app.app_context():
        try:
            with app.test_client() as client:
                response = client.get('/health')
                if response.status_code == 200:
                    return True, "API endpoints are healthy"
                return False, f"API returned status {response.status_code}"
        except Exception as e:
            return False, f"API error: {str(e)}"

def run_all_checks():
    """Run all health checks"""
    print("\n" + "="*60)
    print(f"Health Check Report - {datetime.utcnow().isoformat()}")
    print("="*60)
    
    checks = {
        "Database": check_database(),
        "Redis": check_redis(),
        "Celery": check_celery(),
        "Disk Space": check_disk_space(),
        "Memory": check_memory(),
        "API Endpoints": check_api_endpoints()
    }
    
    all_healthy = True
    for name, (healthy, message) in checks.items():
        status = "✓ OK" if healthy else "✗ FAIL"
        print(f"{status} | {name}: {message}")
        if not healthy:
            all_healthy = False
    
    print("\n" + "="*60)
    if all_healthy:
        print("OVERALL STATUS: HEALTHY")
    else:
        print("OVERALL STATUS: UNHEALTHY - Issues detected")
    
    return all_healthy

if __name__ == '__main__':
    healthy = run_all_checks()
    sys.exit(0 if healthy else 1)