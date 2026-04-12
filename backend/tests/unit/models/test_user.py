"""
Test User Model
"""
import pytest
from datetime import datetime, timedelta
from app.models.user import User
from app.models.profile import Profile
from app.models.user_preference import UserPreference

class TestUserModel:
    """Test User Model"""

    def test_create_user(self, db_session):
        """Test creating a user"""
        user = User(
            email='test@example.com',
            first_name='Test',
            last_name='User',
            is_active=True
        )
        user.set_password('Test123!@#')
        db_session.add(user)
        db_session.commit()
        
        assert user.user_id is not None
        assert user.email == 'test@example.com'
        assert user.full_name == 'Test User'
        assert user.check_password('Test123!@#') == True

    def test_user_password_hashing(self, db_session):
        """Test password hashing"""
        user = User(email='test@example.com', first_name='Test', last_name='User')
        user.set_password('MySecret123!@#')
        
        assert user.password_hash != 'MySecret123!@#'
        assert user.check_password('MySecret123!@#') == True
        assert user.check_password('WrongPassword') == False

    def test_user_tokens(self, db_session, test_user):
        """Test token generation"""
        tokens = test_user.get_tokens()
        assert 'access_token' in tokens
        assert 'refresh_token' in tokens
        assert tokens['token_type'] == 'Bearer'

    def test_user_to_dict(self, db_session, test_user):
        """Test user to dict conversion"""
        user_dict = test_user.to_dict()
        assert user_dict['user_id'] == test_user.user_id
        assert user_dict['email'] == test_user.email
        assert user_dict['full_name'] == test_user.full_name
        assert 'password_hash' not in user_dict

    def test_user_soft_delete(self, db_session, test_user):
        """Test soft delete user"""
        test_user.soft_delete()
        assert test_user.is_active == False
        assert test_user.deleted_at is not None
        
        test_user.restore()
        assert test_user.is_active == True
        assert test_user.deleted_at is None

    def test_user_profile_relationship(self, db_session, test_user):
        """Test user-profile relationship"""
        profile = Profile(user_id=test_user.user_id, bio='Test bio')
        db_session.add(profile)
        db_session.commit()
        
        assert test_user.profile is not None
        assert test_user.profile.bio == 'Test bio'

    def test_user_preferences_relationship(self, db_session, test_user):
        """Test user-preferences relationship"""
        prefs = UserPreference(user_id=test_user.user_id, theme='dark')
        db_session.add(prefs)
        db_session.commit()
        
        assert test_user.preferences_rel is not None
        assert test_user.preferences_rel.theme == 'dark'