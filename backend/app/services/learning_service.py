"""
Learning Service - Educational resources management
"""
from datetime import datetime
from sqlalchemy import desc, func

from app.extensions import db
from app.models.learning_resource import LearningResource, ResourceCompletion
from app.models.user import User
from app.utils.logger import get_logger

logger = get_logger(__name__)

class LearningService:
    """Service for learning resources"""

    def get_resources(self, category: str = None, content_type: str = None,
                      difficulty: str = None, page: int = 1, per_page: int = 20) -> dict:
        """Get learning resources with filters"""
        query = LearningResource.query.filter_by(is_published=True)

        if category:
            query = query.filter_by(category=category)
        if content_type:
            query = query.filter_by(content_type=content_type)
        if difficulty:
            query = query.filter_by(difficulty_level=difficulty)

        paginated = query.order_by(desc(LearningResource.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'success': True,
            'resources': [r.to_dict() for r in paginated.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': paginated.total,
                'pages': paginated.pages
            }
        }

    def get_resource(self, resource_id: int, user_id: int = None) -> dict:
        """Get specific resource"""
        resource = LearningResource.query.get(resource_id)

        if not resource or not resource.is_published:
            return {'success': False, 'error': 'NOT_FOUND', 'message': 'Resource not found'}

        # Increment view count
        resource.increment_views()

        # Track user progress if logged in
        progress = None
        if user_id:
            progress = ResourceCompletion.query.filter_by(
                user_id=user_id,
                resource_id=resource_id
            ).first()

        return {
            'success': True,
            'resource': resource.to_dict(),
            'progress': progress.to_dict() if progress else None
        }

    def track_progress(self, user_id: int, resource_id: int,
                       progress_percent: int, position: int = None,
                       time_spent: int = None) -> dict:
        """Track user's progress on a resource"""
        try:
            # Get or create completion record
            completion = ResourceCompletion.query.filter_by(
                user_id=user_id,
                resource_id=resource_id
            ).first()

            if not completion:
                completion = ResourceCompletion(
                    user_id=user_id,
                    resource_id=resource_id
                )
                db.session.add(completion)

            completion.update_progress(progress_percent, position, time_spent)

            return {
                'success': True,
                'progress': completion.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Progress tracking error: {str(e)}")
            return {'success': False, 'error': 'TRACK_FAILED', 'message': 'Failed to track progress'}

    def mark_completed(self, user_id: int, resource_id: int, rating: int = None,
                       feedback: str = None) -> dict:
        """Mark resource as completed"""
        try:
            completion = ResourceCompletion.query.filter_by(
                user_id=user_id,
                resource_id=resource_id
            ).first()

            if not completion:
                completion = ResourceCompletion(
                    user_id=user_id,
                    resource_id=resource_id
                )
                db.session.add(completion)

            completion.mark_completed()

            if rating:
                # Update resource rating
                resource = LearningResource.query.get(resource_id)
                if resource:
                    resource.add_rating(rating)

                completion.rating = rating
                completion.feedback = feedback
                db.session.commit()

            return {
                'success': True,
                'message': 'Resource marked as completed',
                'progress': completion.to_dict()
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Complete resource error: {str(e)}")
            return {'success': False, 'error': 'COMPLETE_FAILED', 'message': 'Failed to mark completed'}

    def get_user_progress(self, user_id: int) -> dict:
        """Get user's learning progress"""
        completions = ResourceCompletion.query.filter_by(
            user_id=user_id
        ).all()

        total_resources = LearningResource.query.filter_by(is_published=True).count()
        completed_resources = [c for c in completions if c.completed]

        return {
            'success': True,
            'stats': {
                'total_resources': total_resources,
                'completed': len(completed_resources),
                'in_progress': len([c for c in completions if not c.completed and c.progress_percent > 0]),
                'completion_rate': (len(completed_resources) / total_resources * 100) if total_resources > 0 else 0
            },
            'resources': [c.to_dict() for c in completions]
        }

    def get_recommendations(self, user_id: int, limit: int = 5) -> dict:
        """Get personalized resource recommendations"""
        # Get user's completed resources
        completed = ResourceCompletion.query.filter_by(
            user_id=user_id,
            completed=True
        ).all()
        completed_ids = [c.resource_id for c in completed]

        # Get user's interests from profile
        from app.models.user_preference import UserPreference
        prefs = UserPreference.query.filter_by(user_id=user_id).first()
        interests = prefs.content.get('interests', []) if prefs else []

        # Get recommendations based on interests and not completed
        query = LearningResource.query.filter(
            LearningResource.is_published == True,
            LearningResource.resource_id.notin_(completed_ids)
        )

        if interests:
            # Filter by categories in interests
            query = query.filter(LearningResource.category.in_(interests))

        recommendations = query.order_by(desc(LearningResource.created_at)).limit(limit).all()

        return {
            'success': True,
            'recommendations': [r.to_dict() for r in recommendations]
        }

    def search_resources(self, query: str, page: int = 1, per_page: int = 20) -> dict:
        """Search learning resources"""
        search_term = f"%{query}%"

        results = LearningResource.query.filter(
            LearningResource.is_published == True,
            db.or_(
                LearningResource.title.ilike(search_term),
                LearningResource.description.ilike(search_term),
                LearningResource.tags.cast(db.String).ilike(search_term)
            )
        ).order_by(desc(LearningResource.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            'success': True,
            'resources': [r.to_dict() for r in results.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': results.total,
                'pages': results.pages
            },
            'query': query
        }