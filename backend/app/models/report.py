"""
Reports model for analytics
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class Report(db.Model):
    """Generated reports for analytics"""
    __tablename__ = 'reports'
    
    report_id = db.Column(db.Integer, primary_key=True)
    report_reference = db.Column(db.String(50), unique=True, nullable=False)
    
    generated_by = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    
    # Report details
    report_type = db.Column(db.String(50))  # donation, user_activity, crisis, volunteer, system, financial
    report_format = db.Column(db.String(10))  # pdf, excel, csv, json, html
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    # Date range
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    date_range_type = db.Column(db.String(20))  # custom, today, week, month, quarter, year
    
    # Filters used
    filters = db.Column(JSONB, default={})
    
    # Data summary
    summary = db.Column(JSONB, default={})
    metrics = db.Column(JSONB, default={})
    charts = db.Column(JSONB, default=[])  # Chart configurations
    
    # File
    file_url = db.Column(db.String(500))
    file_size = db.Column(db.Integer)  # in bytes
    file_name = db.Column(db.String(255))
    
    # Status
    status = db.Column(db.String(20), default='pending')  # pending, generating, completed, failed
    progress = db.Column(db.Integer, default=0)  # 0-100
    error_message = db.Column(db.Text)
    
    # Schedule
    is_scheduled = db.Column(db.Boolean, default=False)
    schedule_cron = db.Column(db.String(100))  # cron expression
    last_generated = db.Column(db.DateTime)
    next_generation = db.Column(db.DateTime)
    
    # Recipients
    recipients = db.Column(JSONB, default=[])  # emails to send to
    
    # Download count
    download_count = db.Column(db.Integer, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    __table_args__ = (
        db.Index('idx_reports_type', 'report_type', 'status'),
        db.Index('idx_reports_date', 'created_at'),
        db.Index('idx_reports_schedule', 'is_scheduled', 'next_generation'),
    )
    
    def __init__(self, **kwargs):
        super(Report, self).__init__(**kwargs)
        if not self.report_reference:
            self.generate_report_reference()
    
    def generate_report_reference(self):
        """Generate unique report reference"""
        import random
        import string
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        self.report_reference = f"RPT{timestamp}{random_chars}"
    
    def start_generation(self):
        """Mark report generation as started"""
        self.status = 'generating'
        db.session.commit()
    
    def mark_completed(self, file_url, file_size, file_name, summary=None, metrics=None):
        """Mark report as completed"""
        self.status = 'completed'
        self.file_url = file_url
        self.file_size = file_size
        self.file_name = file_name
        if summary:
            self.summary = summary
        if metrics:
            self.metrics = metrics
        self.progress = 100
        self.completed_at = datetime.utcnow()
        db.session.commit()
    
    def mark_failed(self, error=None):
        """Mark report as failed"""
        self.status = 'failed'
        if error:
            self.error_message = error
        db.session.commit()
    
    def update_progress(self, percent):
        """Update generation progress"""
        self.progress = percent
        db.session.commit()
    
    def increment_download(self):
        """Increment download count"""
        self.download_count += 1
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'report_id': self.report_id,
            'report_reference': self.report_reference,
            'report_type': self.report_type,
            'title': self.title,
            'description': self.description,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'filters': self.filters,
            'status': self.status,
            'progress': self.progress,
            'file_url': self.file_url,
            'file_name': self.file_name,
            'file_size': self.file_size,
            'download_count': self.download_count,
            'is_scheduled': self.is_scheduled,
            'created_at': self.created_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def __repr__(self):
        return f'<Report {self.report_reference}: {self.title}>'