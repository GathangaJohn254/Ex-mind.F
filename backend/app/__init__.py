"""
Ex-Mind Application Factory
"""
from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from flask_socketio import SocketIO
from celery import Celery

from app.extensions import db, jwt, bcrypt, ma, cache, limiter
from app.config import config_by_name
from app.utils.logger import setup_logging

# Initialize extensions
migrate = Migrate()
socketio = SocketIO(cors_allowed_origins="*")
celery = Celery(__name__, broker=config_by_name['dev'].CELERY_BROKER_URL)

def create_app(config_name='dev'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config_by_name[config_name])
    
    # Setup logging
    setup_logging(app)
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    ma.init_app(app)
    cache.init_app(app)
    limiter.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app, cors_allowed_origins="*")
    
    # Configure CORS
    CORS(app, resources={r"/api/*": {"origins": app.config['CORS_ORIGINS']}})
    
    # Register blueprints
    from app.routes import (
        auth_routes, user_routes, chat_routes, mood_routes,
        journal_routes, booking_routes, donation_routes, mpesa_routes,
        circle_support_routes, daily_checkin_routes, learn_grow_routes,
        preference_routes, report_routes, admin_routes, crisis_routes,
        volunteer_routes, notification_routes, webhook_routes
    )
    
    # API v1 blueprints
    api_v1 = '/api/v1'
    
    app.register_blueprint(auth_routes.bp, url_prefix=f'{api_v1}/auth')
    app.register_blueprint(user_routes.bp, url_prefix=f'{api_v1}/users')
    app.register_blueprint(chat_routes.bp, url_prefix=f'{api_v1}/chat')
    app.register_blueprint(mood_routes.bp, url_prefix=f'{api_v1}/mood')
    app.register_blueprint(journal_routes.bp, url_prefix=f'{api_v1}/journal')
    app.register_blueprint(booking_routes.bp, url_prefix=f'{api_v1}/bookings')
    app.register_blueprint(donation_routes.bp, url_prefix=f'{api_v1}/donations')
    app.register_blueprint(mpesa_routes.bp, url_prefix=f'{api_v1}/mpesa')
    app.register_blueprint(circle_support_routes.bp, url_prefix=f'{api_v1}/circle-support')
    app.register_blueprint(daily_checkin_routes.bp, url_prefix=f'{api_v1}/daily-checkin')
    app.register_blueprint(learn_grow_routes.bp, url_prefix=f'{api_v1}/learn-grow')
    app.register_blueprint(preference_routes.bp, url_prefix=f'{api_v1}/preferences')
    app.register_blueprint(report_routes.bp, url_prefix=f'{api_v1}/reports')
    app.register_blueprint(admin_routes.bp, url_prefix=f'{api_v1}/admin')
    app.register_blueprint(crisis_routes.bp, url_prefix=f'{api_v1}/crisis')
    app.register_blueprint(volunteer_routes.bp, url_prefix=f'{api_v1}/volunteer')
    app.register_blueprint(notification_routes.bp, url_prefix=f'{api_v1}/notifications')
    app.register_blueprint(webhook_routes.bp, url_prefix=f'{api_v1}/webhooks')
    
    # Register error handlers
    from app.middleware.error_handler import register_error_handlers
    register_error_handlers(app)
    
    # Register CLI commands
    from app.cli import register_commands
    register_commands(app)
    
    @app.route('/health')
    def health_check():
        """Health check endpoint"""
        return {'status': 'healthy', 'service': 'Ex-Mind API'}, 200
    
    return app