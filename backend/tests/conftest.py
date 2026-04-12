"""
Pytest configuration and fixtures
"""
import pytest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from tests.fixtures.user_fixtures import *
from tests.fixtures.donation_fixtures import *
from tests.fixtures.conversation_fixtures import *

@pytest.fixture
def app():
    """Create Flask app for testing"""
    app = create_app('test')
    return app

@pytest.fixture
def db_session(app):
    """Create database session for testing"""
    with app.app_context():
        db.create_all()
        yield db
        db.session.rollback()
        db.drop_all()

@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()