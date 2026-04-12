"""
Test Helpers
"""
import pytest
from datetime import datetime, date
from app.utils.helpers import Helpers

class TestHelpers:
    """Test Helper Functions"""

    def test_generate_random_string(self):
        """Test random string generation"""
        result = Helpers.generate_random_string(10)
        assert len(result) == 10
        assert isinstance(result, str)

    def test_generate_otp(self):
        """Test OTP generation"""
        otp = Helpers.generate_otp(6)
        assert len(otp) == 6
        assert otp.isdigit()

    def test_generate_uuid(self):
        """Test UUID generation"""
        uuid = Helpers.generate_uuid()
        assert len(uuid) == 36
        assert uuid.count('-') == 4

    def test_generate_reference(self):
        """Test reference generation"""
        ref = Helpers.generate_reference('TEST')
        assert ref.startswith('TEST')
        assert len(ref) > 10

    def test_truncate(self):
        """Test string truncation"""
        text = "This is a very long string that should be truncated"
        truncated = Helpers.truncate(text, 20)
        assert len(truncated) <= 23  # 20 + '...'
        assert truncated.endswith('...')

    def test_safe_json_parse(self):
        """Test safe JSON parsing"""
        json_str = '{"key": "value"}'
        result = Helpers.safe_json_parse(json_str)
        assert result == {'key': 'value'}

    def test_safe_json_parse_invalid(self):
        """Test safe JSON parsing with invalid input"""
        result = Helpers.safe_json_parse('invalid json')
        assert result is None

    def test_merge_dicts(self):
        """Test dictionary merging"""
        dict1 = {'a': 1, 'b': {'c': 2}}
        dict2 = {'b': {'d': 3}, 'e': 4}
        
        merged = Helpers.merge_dicts(dict1, dict2)
        assert merged['a'] == 1
        assert merged['b']['c'] == 2
        assert merged['b']['d'] == 3
        assert merged['e'] == 4

    def test_get_nested_value(self):
        """Test nested value extraction"""
        data = {'a': {'b': {'c': 'value'}}}
        result = Helpers.get_nested_value(data, 'a.b.c')
        assert result == 'value'

    def test_get_nested_value_default(self):
        """Test nested value with default"""
        data = {'a': {'b': {}}}
        result = Helpers.get_nested_value(data, 'a.b.c', 'default')
        assert result == 'default'

    def test_format_currency(self):
        """Test currency formatting"""
        result = Helpers.format_currency(1234.56)
        assert result == 'KES 1,234.56'

    def test_format_percentage(self):
        """Test percentage formatting"""
        result = Helpers.format_percentage(45.678, 1)
        assert result == '45.7%'

    def test_format_duration(self):
        """Test duration formatting"""
        assert Helpers.format_duration(30) == '30s'
        assert Helpers.format_duration(90) == '1m'
        assert Helpers.format_duration(3660) == '1h 1m'

    def test_mask_email(self):
        """Test email masking"""
        result = Helpers.mask_email('test@example.com')
        assert result == 't**t@example.com'

    def test_mask_phone(self):
        """Test phone masking"""
        result = Helpers.mask_phone('254712345678')
        assert result == '********5678'