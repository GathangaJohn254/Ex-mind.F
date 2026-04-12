"""
Learn & Grow Schemas - Validation for learning resources
"""
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

class LearningResourceSchema(Schema):
    """Learning resource response schema"""
    resource_id = fields.Int()
    title = fields.Str()
    description = fields.Str()
    content_type = fields.Str()
    category = fields.Str()
    subcategory = fields.Str()
    tags = fields.List(fields.Str())
    featured_image = fields.Str()
    thumbnail_url = fields.Str()
    video_url = fields.Str()
    audio_url = fields.Str()
    duration_minutes = fields.Int()
    author = fields.Str()
    difficulty_level = fields.Str()
    language = fields.Str()
    views = fields.Int()
    likes = fields.Int()
    average_rating = fields.Float()
    rating_count = fields.Int()
    is_featured = fields.Bool()
    is_premium = fields.Bool()
    slug = fields.Str()
    created_at = fields.DateTime()

class ProgressUpdateSchema(Schema):
    """Progress update request schema"""
    progress_percent = fields.Int(required=True, validate=validate.Range(min=0, max=100))
    position = fields.Int()
    time_spent = fields.Int(validate=validate.Range(min=0))
    
    @validates_schema
    def validate_progress(self, data, **kwargs):
        """Validate progress"""
        if data.get('progress_percent') == 100:
            # Completed
            pass

class ResourceCompletionSchema(Schema):
    """Resource completion response schema"""
    completion_id = fields.Int()
    resource_id = fields.Int()
    progress_percent = fields.Int()
    completed = fields.Bool()
    completed_at = fields.DateTime()
    time_spent_seconds = fields.Int()
    rating = fields.Int()
    last_position = fields.Int()
    last_accessed = fields.DateTime()

class ResourceFilterSchema(Schema):
    """Resource filter schema"""
    category = fields.Str()
    content_type = fields.Str(validate=validate.OneOf(['article', 'video', 'exercise', 'podcast', 'infographic', 'course']))
    difficulty = fields.Str(validate=validate.OneOf(['beginner', 'intermediate', 'advanced']))
    language = fields.Str(validate=validate.OneOf(['en', 'sw']))
    featured = fields.Bool()
    search = fields.Str()
    page = fields.Int(missing=1)
    per_page = fields.Int(missing=20)

class ResourceRatingSchema(Schema):
    """Resource rating schema"""
    rating = fields.Int(required=True, validate=validate.Range(min=1, max=5))
    feedback = fields.Str(validate=validate.Length(max=500))

class UserProgressSchema(Schema):
    """User progress response schema"""
    stats = fields.Dict()
    resources = fields.List(fields.Nested(ResourceCompletionSchema))
    recommendations = fields.List(fields.Nested(LearningResourceSchema))