"""
Journal Validator - Validation for journal-related data
"""
from typing import Dict, Any, Tuple

class JournalValidator:
    """Validator for journal data"""

    ALLOWED_ENTRY_TYPES = ['personal', 'gratitude', 'reflection', 'therapy']
    MAX_TITLE_LENGTH = 200
    MAX_CONTENT_LENGTH = 10000
    MAX_TAGS = 10
    MAX_TAG_LENGTH = 30

    @staticmethod
    def validate_title(title: str) -> Tuple[bool, str]:
        """Validate journal title"""
        if title and len(title) > JournalValidator.MAX_TITLE_LENGTH:
            return False, f"Title must be less than {JournalValidator.MAX_TITLE_LENGTH} characters"
        
        return True, ""

    @staticmethod
    def validate_content(content: str) -> Tuple[bool, str]:
        """Validate journal content"""
        if not content or not content.strip():
            return False, "Content is required"
        
        if len(content) > JournalValidator.MAX_CONTENT_LENGTH:
            return False, f"Content must be less than {JournalValidator.MAX_CONTENT_LENGTH} characters"
        
        return True, ""

    @staticmethod
    def validate_entry_type(entry_type: str) -> Tuple[bool, str]:
        """Validate entry type"""
        if not entry_type:
            return True, ""  # Defaults to personal
        
        if entry_type not in JournalValidator.ALLOWED_ENTRY_TYPES:
            return False, f"Invalid entry type. Allowed: {', '.join(JournalValidator.ALLOWED_ENTRY_TYPES)}"
        
        return True, ""

    @staticmethod
    def validate_tags(tags: list) -> Tuple[bool, str]:
        """Validate journal tags"""
        if not tags:
            return True, ""
        
        if len(tags) > JournalValidator.MAX_TAGS:
            return False, f"Cannot have more than {JournalValidator.MAX_TAGS} tags"
        
        for tag in tags:
            if len(tag) > JournalValidator.MAX_TAG_LENGTH:
                return False, f"Tag '{tag}' exceeds {JournalValidator.MAX_TAG_LENGTH} characters"
        
        return True, ""

    @staticmethod
    def validate_journal_data(data: Dict[str, Any]) -> Dict[str, list]:
        """Validate complete journal data"""
        errors = {}
        
        # Title
        if 'title' in data:
            valid, msg = JournalValidator.validate_title(data['title'])
            if not valid:
                errors['title'] = [msg]
        
        # Content is required
        if 'content' not in data:
            errors['content'] = ["Content is required"]
        else:
            valid, msg = JournalValidator.validate_content(data['content'])
            if not valid:
                errors['content'] = [msg]
        
        # Entry type
        if 'entry_type' in data:
            valid, msg = JournalValidator.validate_entry_type(data['entry_type'])
            if not valid:
                errors['entry_type'] = [msg]
        
        # Tags
        if 'tags' in data:
            valid, msg = JournalValidator.validate_tags(data['tags'])
            if not valid:
                errors['tags'] = [msg]
        
        return errors