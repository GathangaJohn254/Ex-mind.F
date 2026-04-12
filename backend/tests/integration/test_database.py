"""
Test Database Integration
"""
import pytest
from datetime import datetime, timedelta
from app.extensions import db
from app.models.user import User
from app.models.profile import Profile
from app.models.donation import Donation
from app.models.booking import Booking
from app.models.conversation import Conversation
from app.models.crisis_alert import CrisisAlert
from app.models.mpesa_transaction import MpesaTransaction

class TestDatabaseIntegration:
    """Test database integration"""

    def test_database_connection(self, db_session):
        """Test database connection"""
        result = db.session.execute('SELECT 1').scalar()
        assert result == 1

    def test_transaction_rollback(self, db_session):
        """Test transaction rollback"""
        try:
            user = User(email='rollback@test.com', first_name='Test', last_name='User')
            user.set_password('Test123!@#')
            db_session.add(user)
            db_session.flush()
            
            # Force an error
            duplicate = User(email='rollback@test.com', first_name='Duplicate', last_name='User')
            db_session.add(duplicate)
            db_session.commit()
        except Exception:
            db_session.rollback()
            
        # Verify user was not created
        user_exists = User.query.filter_by(email='rollback@test.com').first()
        assert user_exists is None

    def test_cascade_delete_user(self, db_session, test_user, test_donation):
        """Test cascade delete user"""
        user_id = test_user.user_id
        
        # Verify relationships exist
        donation = Donation.query.filter_by(user_id=user_id).first()
        assert donation is not None
        
        # Delete user
        db_session.delete(test_user)
        db_session.commit()
        
        # Verify relationships are handled (SET NULL)
        donation = Donation.query.filter_by(donation_id=test_donation.donation_id).first()
        assert donation.user_id is None

    def test_unique_constraint(self, db_session, test_user):
        """Test unique constraint on email"""
        duplicate = User(
            email=test_user.email,
            first_name='Duplicate',
            last_name='User'
        )
        db_session.add(duplicate)
        
        with pytest.raises(Exception):
            db_session.commit()
        db_session.rollback()

    def test_foreign_key_constraint(self, db_session, test_user):
        """Test foreign key constraint"""
        # Try to create donation with non-existent user
        donation = Donation(
            user_id=99999,
            amount=100,
            currency='KES'
        )
        db_session.add(donation)
        
        with pytest.raises(Exception):
            db_session.commit()
        db_session.rollback()

    def test_json_field_operations(self, db_session, test_user):
        """Test JSON field operations"""
        user = test_user
        user.preferences = {
            'theme': 'dark',
            'language': 'sw',
            'notifications': {
                'email': True,
                'sms': False
            }
        }
        db_session.commit()
        
        # Query by JSON field
        from sqlalchemy import cast
        from sqlalchemy.dialects.postgresql import JSONB
        
        users = User.query.filter(
            User.preferences['language'].astext == 'sw'
        ).all()
        
        assert len(users) >= 1
        assert users[0].preferences['language'] == 'sw'

    def test_full_text_search(self, db_session, test_user):
        """Test full text search"""
        user = test_user
        user.first_name = 'SearchTest'
        user.last_name = 'User'
        db_session.commit()
        
        # Simple search using ILIKE
        results = User.query.filter(
            User.first_name.ilike('%search%')
        ).all()
        
        assert len(results) >= 1

    def test_date_range_query(self, db_session, test_user, test_donation):
        """Test date range queries"""
        start_date = datetime.utcnow() - timedelta(days=30)
        end_date = datetime.utcnow() + timedelta(days=1)
        
        donations = Donation.query.filter(
            Donation.created_at.between(start_date, end_date)
        ).all()
        
        assert len(donations) >= 1

    def test_aggregation_query(self, db_session, test_user, test_donations):
        """Test aggregation queries"""
        from sqlalchemy import func
        
        total_amount = db.session.query(
            func.sum(Donation.amount)
        ).filter(
            Donation.user_id == test_user.user_id
        ).scalar()
        
        assert total_amount is not None
        assert total_amount > 0

    def test_join_query(self, db_session, test_user, test_donation):
        """Test join queries"""
        results = db.session.query(
            User.email,
            Donation.amount,
            Donation.payment_status
        ).join(
            Donation, Donation.user_id == User.user_id
        ).filter(
            User.user_id == test_user.user_id
        ).all()
        
        assert len(results) >= 1
        assert results[0].email == test_user.email

    def test_pagination(self, db_session, test_users):
        """Test pagination"""
        page = 1
        per_page = 5
        
        users = User.query.order_by(User.user_id).limit(per_page).offset((page - 1) * per_page).all()
        assert len(users) <= per_page

    def test_bulk_insert(self, db_session):
        """Test bulk insert"""
        users = []
        for i in range(10):
            user = User(
                email=f'bulk{i}@test.com',
                first_name=f'Bulk{i}',
                last_name='User'
            )
            user.set_password('Test123!@#')
            users.append(user)
        
        db_session.bulk_save_objects(users)
        db_session.commit()
        
        count = User.query.filter(User.email.like('bulk%@test.com')).count()
        assert count == 10