"""
Learning Resources model (Learn & Grow)
"""
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

from app.extensions import db

class LearningResource(db.Model):
    """Educational resources for mental health"""
    __tablename__ = 'learning_resources'
    
    resource_id = db.Column(db.Integer, primary_key=True)
    
    # Content
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    content = db.Column(db.Text)  # For articles
    content_type = db.Column(db.String(50))  # article, video, exercise, podcast, infographic, course
    
    # Categories
    category = db.Column(db.String(50))  # anxiety, depression, stress, mindfulness, cbt, dbt, ptsd, bipolar
    subcategory = db.Column(db.String(50))
    tags = db.Column(JSONB, default=[])
    
    # Media
    featured_image = db.Column(db.String(500))
    thumbnail_url = db.Column(db.String(500))
    video_url = db.Column(db.String(500))
    audio_url = db.Column(db.String(500))
    file_url = db.Column(db.String(500))
    duration_minutes = db.Column(db.Integer)  # For videos/exercises
    
    # Metadata
    author = db.Column(db.String(100))
    source = db.Column(db.String(100))
    difficulty_level = db.Column(db.String(20))  # beginner, intermediate, advanced
    language = db.Column(db.String(10), default='en')
    
    # Engagement
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    shares = db.Column(db.Integer, default=0)
    saves = db.Column(db.Integer, default=0)
    average_rating = db.Column(db.Float, default=0)
    rating_count = db.Column(db.Integer, default=0)
    
    # Status
    is_published = db.Column(db.Boolean, default=False)
    is_featured = db.Column(db.Boolean, default=False)
    is_premium = db.Column(db.Boolean, default=False)
    published_at = db.Column(db.DateTime)
    
    # SEO
    slug = db.Column(db.String(200), unique=True)
    meta_title = db.Column(db.String(200))
    meta_description = db.Column(db.String(500))
    meta_keywords = db.Column(db.String(500))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    completions = db.relationship('ResourceCompletion', backref='resource', lazy='dynamic')
    
    __table_args__ = (
        db.Index('idx_resources_category', 'category', 'is_published'),
        db.Index('idx_resources_type', 'content_type'),
        db.Index('idx_resources_slug', 'slug'),
    )
    
    def generate_slug(self):
        """Generate URL slug from title"""
        import re
        slug = re.sub(r'[^\w\s-]', '', self.title).strip().lower()
        slug = re.sub(r'[-\s]+', '-', slug)
        self.slug = slug
    
    def increment_views(self):
        """Increment view count"""
        self.views += 1
        db.session.commit()
    
    def add_rating(self, rating):
        """Add a rating and update average"""
        total = (self.average_rating * self.rating_count) + rating
        self.rating_count += 1
        self.average_rating = total / self.rating_count
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'resource_id': self.resource_id,
            'title': self.title,
            'description': self.description,
            'content': self.content[:500] + '...' if self.content and len(self.content) > 500 else self.content,
            'content_type': self.content_type,
            'category': self.category,
            'subcategory': self.subcategory,
            'tags': self.tags,
            'featured_image': self.featured_image,
            'thumbnail_url': self.thumbnail_url,
            'video_url': self.video_url,
            'audio_url': self.audio_url,
            'duration_minutes': self.duration_minutes,
            'author': self.author,
            'difficulty_level': self.difficulty_level,
            'language': self.language,
            'views': self.views,
            'likes': self.likes,
            'average_rating': float(self.average_rating) if self.average_rating else 0,
            'rating_count': self.rating_count,
            'is_featured': self.is_featured,
            'is_premium': self.is_premium,
            'slug': self.slug,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<LearningResource {self.resource_id}: {self.title}>'

class ResourceCompletion(db.Model):
    """Track user completion of resources"""
    __tablename__ = 'resource_completions'
    
    completion_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey('learning_resources.resource_id', ondelete='CASCADE'), nullable=False)
    
    # Progress
    progress_percent = db.Column(db.Integer, default=0)  # 0-100
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    
    # Time spent
    time_spent_seconds = db.Column(db.Integer, default=0)
    
    # Feedback
    rating = db.Column(db.Integer)  # 1-5
    feedback = db.Column(db.Text)
    
    # Notes
    notes = db.Column(db.Text)
    
    # Bookmarks (positions in video/article)
    bookmarks = db.Column(JSONB, default=[])
    last_position = db.Column(db.Integer, default=0)  # seconds or scroll position
    
    # Timestamps
    last_accessed = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'resource_id', name='unique_user_resource'),
    )
    
    def mark_completed(self):
        """Mark resource as completed"""
        self.completed = True
        self.completed_at = datetime.utcnow()
        self.progress_percent = 100
        db.session.commit()
    
    def update_progress(self, percent, position=None, time_spent=None):
        """Update progress percentage"""
        self.progress_percent = percent
        self.last_accessed = datetime.utcnow()
        
        if position is not None:
            self.last_position = position
        
        if time_spent is not None:
            self.time_spent_seconds += time_spent
        
        if percent >= 100:
            self.mark_completed()
        else:
            db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'completion_id': self.completion_id,
            'resource_id': self.resource_id,
            'progress_percent': self.progress_percent,
            'completed': self.completed,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'time_spent_seconds': self.time_spent_seconds,
            'rating': self.rating,
            'last_position': self.last_position,
            'last_accessed': self.last_accessed.isoformat() if self.last_accessed else None
        }
    
    def __repr__(self):
        return f'<ResourceCompletion User:{self.user_id} Resource:{self.resource_id}>'