"""
Date Utilities
"""
from datetime import datetime, date, timedelta
import pytz

class DateUtils:
    """Helper functions for date handling"""

    KENYA_TZ = pytz.timezone('Africa/Nairobi')
    UTC = pytz.UTC

    @classmethod
    def now(cls, tz=None):
        """Get current datetime"""
        if tz:
            return datetime.now(tz)
        return datetime.utcnow()

    @classmethod
    def today(cls):
        """Get today's date"""
        return date.today()

    @classmethod
    def to_kenya_time(cls, dt: datetime):
        """Convert to Kenya timezone"""
        if dt.tzinfo is None:
            dt = cls.UTC.localize(dt)
        return dt.astimezone(cls.KENYA_TZ)

    @classmethod
    def to_utc(cls, dt: datetime):
        """Convert to UTC"""
        if dt.tzinfo is None:
            dt = cls.KENYA_TZ.localize(dt)
        return dt.astimezone(cls.UTC)

    @classmethod
    def format_date(cls, dt: date, format: str = "%Y-%m-%d"):
        """Format date"""
        if not dt:
            return None
        return dt.strftime(format)

    @classmethod
    def format_datetime(cls, dt: datetime, format: str = "%Y-%m-%d %H:%M:%S"):
        """Format datetime"""
        if not dt:
            return None
        return dt.strftime(format)

    @classmethod
    def parse_date(cls, date_str: str, format: str = "%Y-%m-%d"):
        """Parse date string"""
        try:
            return datetime.strptime(date_str, format).date()
        except (ValueError, TypeError):
            return None

    @classmethod
    def parse_datetime(cls, dt_str: str, format: str = "%Y-%m-%dT%H:%M:%S.%fZ"):
        """Parse datetime string"""
        try:
            return datetime.strptime(dt_str, format)
        except (ValueError, TypeError):
            try:
                return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
            except (ValueError, TypeError):
                return None

    @classmethod
    def get_date_range(cls, days: int):
        """Get date range for last N days"""
        end = cls.today()
        start = end - timedelta(days=days)
        return start, end

    @classmethod
    def get_week_range(cls, date: date = None):
        """Get week range for given date"""
        if not date:
            date = cls.today()
        start = date - timedelta(days=date.weekday())
        end = start + timedelta(days=6)
        return start, end

    @classmethod
    def get_month_range(cls, date: date = None):
        """Get month range for given date"""
        if not date:
            date = cls.today()
        start = date.replace(day=1)
        if date.month == 12:
            end = date.replace(year=date.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end = date.replace(month=date.month + 1, day=1) - timedelta(days=1)
        return start, end

    @classmethod
    def is_future(cls, dt: datetime):
        """Check if datetime is in future"""
        return dt > cls.now()

    @classmethod
    def is_past(cls, dt: datetime):
        """Check if datetime is in past"""
        return dt < cls.now()

    @classmethod
    def age(cls, birth_date: date):
        """Calculate age from birth date"""
        today = cls.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

    @classmethod
    def days_between(cls, start: date, end: date):
        """Calculate days between two dates"""
        return (end - start).days

    @classmethod
    def hours_between(cls, start: datetime, end: datetime):
        """Calculate hours between two datetimes"""
        return (end - start).total_seconds() / 3600

    @classmethod
    def get_weekday_name(cls, dt: date, language: str = 'en'):
        """Get weekday name"""
        days_en = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        days_sw = ['Jumatatu', 'Jumanne', 'Jumatano', 'Alhamisi', 'Ijumaa', 'Jumamosi', 'Jumapili']
        
        weekday = dt.weekday()
        if language == 'sw':
            return days_sw[weekday]
        return days_en[weekday]