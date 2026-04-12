"""
Logging configuration
"""
import logging
import sys
from logging.handlers import RotatingFileHandler
import os

def setup_logging(app):
    """Setup application logging"""
    log_level = getattr(logging, app.config.get('LOG_LEVEL', 'INFO'))
    log_file = app.config.get('LOG_FILE', 'logs/app.log')
    
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Clear existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_format)
    root_logger.addHandler(console_handler)
    
    # File handler (with rotation)
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=app.config.get('LOG_MAX_BYTES', 10 * 1024 * 1024),
        backupCount=app.config.get('LOG_BACKUP_COUNT', 5)
    )
    file_handler.setLevel(log_level)
    file_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    file_handler.setFormatter(file_format)
    root_logger.addHandler(file_handler)
    
    # Reduce logging from noisy libraries
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    
    # Log startup
    root_logger.info(f"Logging configured. Level: {log_level}, File: {log_file}")

def get_logger(name):
    """Get a logger instance"""
    return logging.getLogger(name)

class Logger:
    """Custom logger class with structured logging"""
    
    def __init__(self, name):
        self.logger = logging.getLogger(name)
    
    def _format_message(self, message, extra=None):
        """Format message with extra data"""
        if extra:
            return f"{message} | {extra}"
        return message
    
    def debug(self, message, extra=None):
        self.logger.debug(self._format_message(message, extra))
    
    def info(self, message, extra=None):
        self.logger.info(self._format_message(message, extra))
    
    def warning(self, message, extra=None):
        self.logger.warning(self._format_message(message, extra))
    
    def error(self, message, extra=None):
        self.logger.error(self._format_message(message, extra))
    
    def critical(self, message, extra=None):
        self.logger.critical(self._format_message(message, extra))
    
    def exception(self, message, extra=None):
        self.logger.exception(self._format_message(message, extra))