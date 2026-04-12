"""
Base Repository - Generic CRUD operations
"""
from typing import Generic, TypeVar, Type, Optional, List, Dict, Any
from sqlalchemy.orm import Query
from app.extensions import db

T = TypeVar('T')

class BaseRepository(Generic[T]):
    """Base repository with common CRUD operations"""

    def __init__(self, model: Type[T]):
        self.model = model

    def get(self, id: int) -> Optional[T]:
        """Get by ID"""
        return self.model.query.get(id)

    def get_by(self, **kwargs) -> Optional[T]:
        """Get by filter"""
        return self.model.query.filter_by(**kwargs).first()

    def get_all(self, **kwargs) -> List[T]:
        """Get all matching filters"""
        query = self.model.query
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.all()

    def get_paginated(self, page: int = 1, per_page: int = 20,
                      order_by: str = None, **kwargs) -> Dict[str, Any]:
        """Get paginated results"""
        query = self.model.query
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)

        if order_by:
            query = query.order_by(order_by)

        paginated = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': paginated.items,
            'total': paginated.total,
            'page': page,
            'per_page': per_page,
            'pages': paginated.pages,
            'has_next': paginated.has_next,
            'has_prev': paginated.has_prev
        }

    def create(self, **kwargs) -> T:
        """Create new record"""
        instance = self.model(**kwargs)
        db.session.add(instance)
        db.session.commit()
        return instance

    def update(self, id: int, **kwargs) -> Optional[T]:
        """Update record by ID"""
        instance = self.get(id)
        if instance:
            for key, value in kwargs.items():
                if hasattr(instance, key):
                    setattr(instance, key, value)
            db.session.commit()
        return instance

    def update_by(self, filters: Dict[str, Any], **kwargs) -> int:
        """Update records by filter"""
        query = self.model.query
        for key, value in filters.items():
            query = query.filter(getattr(self.model, key) == value)
        count = query.update(kwargs)
        db.session.commit()
        return count

    def delete(self, id: int) -> bool:
        """Delete record by ID"""
        instance = self.get(id)
        if instance:
            db.session.delete(instance)
            db.session.commit()
            return True
        return False

    def delete_by(self, **kwargs) -> int:
        """Delete records by filter"""
        query = self.model.query
        for key, value in kwargs.items():
            query = query.filter(getattr(self.model, key) == value)
        count = query.delete()
        db.session.commit()
        return count

    def exists(self, **kwargs) -> bool:
        """Check if record exists"""
        return self.model.query.filter_by(**kwargs).first() is not None

    def count(self, **kwargs) -> int:
        """Count records matching filters"""
        query = self.model.query
        for key, value in kwargs.items():
            query = query.filter(getattr(self.model, key) == value)
        return query.count()