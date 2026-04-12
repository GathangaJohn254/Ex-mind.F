"""
Report Schemas - Validation for report generation
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError
from datetime import datetime

class ReportRequestSchema(Schema):
    """Report generation request schema"""
    report_type = fields.Str(required=True, validate=validate.OneOf(['donation', 'crisis', 'user_activity', 'system_health', 'custom']))
    start_date = fields.DateTime()
    end_date = fields.DateTime()
    format = fields.Str(missing='json', validate=validate.OneOf(['json', 'csv', 'excel', 'pdf']))
    filters = fields.Dict()
    
    @validates_schema
    def validate_date_range(self, data, **kwargs):
        """Validate date range"""
        if data.get('start_date') and data.get('end_date'):
            if data['start_date'] > data['end_date']:
                raise ValidationError('Start date must be before end date')
            # Max 1 year range
            if (data['end_date'] - data['start_date']).days > 365:
                raise ValidationError('Date range cannot exceed 365 days')

class ScheduledReportSchema(Schema):
    """Scheduled report schema"""
    report_type = fields.Str(required=True, validate=validate.OneOf(['donation', 'crisis', 'user_activity', 'system_health']))
    schedule = fields.Str(required=True, validate=validate.OneOf(['daily', 'weekly', 'monthly']))
    format = fields.Str(missing='json', validate=validate.OneOf(['json', 'csv', 'excel', 'pdf']))
    recipients = fields.List(fields.Email(), required=True, validate=validate.Length(min=1))
    filters = fields.Dict()

class ReportSchema(Schema):
    """Report response schema"""
    report_id = fields.Int()
    report_reference = fields.Str()
    report_type = fields.Str()
    title = fields.Str()
    description = fields.Str()
    start_date = fields.DateTime()
    end_date = fields.DateTime()
    status = fields.Str()
    progress = fields.Int()
    file_url = fields.Str()
    file_name = fields.Str()
    file_size = fields.Int()
    download_count = fields.Int()
    is_scheduled = fields.Bool()
    created_at = fields.DateTime()
    completed_at = fields.DateTime()

class ReportListSchema(Schema):
    """Report list response schema"""
    reports = fields.List(fields.Nested(ReportSchema))
    pagination = fields.Dict()

class DonationReportSchema(Schema):
    """Donation report schema"""
    period = fields.Dict()
    summary = fields.Dict()
    breakdown = fields.Dict()
    donations = fields.List(fields.Dict())

class CrisisReportSchema(Schema):
    """Crisis report schema"""
    period = fields.Dict()
    summary = fields.Dict()
    breakdown = fields.Dict()
    crises = fields.List(fields.Dict())

class UserActivityReportSchema(Schema):
    """User activity report schema"""
    period = fields.Dict()
    summary = fields.Dict()
    daily_breakdown = fields.List(fields.Dict())

class SystemHealthReportSchema(Schema):
    """System health report schema"""
    timestamp = fields.DateTime()
    summary = fields.Dict()
    system_health = fields.Dict()