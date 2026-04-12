"""
User test fixtures
"""
import pytest
from datetime import datetime
from app.models.user import User
from app.models.profile import Profile
from app.models.user_preference import UserPreference

@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    user = User(
        email='test@example.com',
        first_name='Test',
        last_name='User',
        is_active=True,
        is_verified=True
    )
    user.set_password('Test123!@#')
    db_session.add(user)
    db_session.commit()
    
    profile = Profile(user_id=user.user_id)
    db_session.add(profile)
    
    prefs = UserPreference(user_id=user.user_id)
    db_session.add(prefs)
    db_session.commit()
    
    return user

@pytest.fixture
def test_admin(db_session):
    """Create a test admin user"""
    admin = User(
        email='admin@test.com',
        first_name='Admin',
        last_name='User',
        is_active=True,
        is_verified=True,
        is_admin=True
    )
    admin.set_password('Admin123!@#')
    db_session.add(admin)
    db_session.commit()
    
    return admin

@pytest.fixture
def test_volunteer(db_session):
    """Create a test volunteer user"""
    volunteer = User(
        email='volunteer@test.com',
        first_name='Volunteer',
        last_name='User',
        is_active=True,
        is_verified=True,
        is_volunteer=True
    )
    volunteer.set_password('Volunteer123!@#')
    db_session.add(volunteer)
    db_session.flush()
    
    from app.models.volunteer import Volunteer
    vol = Volunteer(
        user_id=volunteer.user_id,
        first_name='Volunteer',
        last_name='User',
        email='volunteer@test.com',
        status='active'
    )
    db_session.add(vol)
    db_session.commit()
    
    return volunteer

@pytest.fixture
def test_users(db_session):
    """Create multiple test users"""
    users = []
    for i in range(5):
        user = User(
            email=f'test{i}@example.com',
            first_name=f'Test{i}',
            last_name=f'User{i}',
            is_active=True,
            is_verified=True
        )
        user.set_password('Test123!@#')
        db_session.add(user)
        users.append(user)
    
    db_session.commit()
    return users