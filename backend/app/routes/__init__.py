"""
Routes initialization - all blueprints are imported and registered in app/__init__.py
"""
from app.routes import (
    auth_routes,
    user_routes,
    chat_routes,
    mood_routes,
    journal_routes,
    booking_routes,
    donation_routes,
    mpesa_routes,
    circle_support_routes,
    daily_checkin_routes,
    learn_grow_routes,
    preference_routes,
    report_routes,
    admin_routes,
    crisis_routes,
    volunteer_routes,
    notification_routes,
    webhook_routes
)

__all__ = [
    'auth_routes',
    'user_routes',
    'chat_routes',
    'mood_routes',
    'journal_routes',
    'booking_routes',
    'donation_routes',
    'mpesa_routes',
    'circle_support_routes',
    'daily_checkin_routes',
    'learn_grow_routes',
    'preference_routes',
    'report_routes',
    'admin_routes',
    'crisis_routes',
    'volunteer_routes',
    'notification_routes',
    'webhook_routes'
]