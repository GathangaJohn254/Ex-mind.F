"""
Conversation test fixtures
"""
import pytest
import uuid
from datetime import datetime
from app.models.conversation import Conversation

@pytest.fixture
def test_conversation(db_session, test_user):
    """Create a test conversation"""
    conversation = Conversation(
        user_id=test_user.user_id,
        session_id=str(uuid.uuid4()),
        conversation_type='ai',
        status='active',
        messages=[
            {'sender': 'user', 'content': 'Hello', 'timestamp': datetime.utcnow().isoformat()},
            {'sender': 'ai', 'content': 'Hi there!', 'timestamp': datetime.utcnow().isoformat()}
        ],
        sentiment_scores=[{'score': 0.5, 'label': 'neutral'}],
        average_sentiment=0.5
    )
    db_session.add(conversation)
    db_session.commit()
    
    return conversation

@pytest.fixture
def test_crisis_conversation(db_session, test_user):
    """Create a test conversation with crisis flags"""
    conversation = Conversation(
        user_id=test_user.user_id,
        session_id=str(uuid.uuid4()),
        conversation_type='ai',
        status='escalated',
        messages=[
            {'sender': 'user', 'content': 'I want to kill myself', 'timestamp': datetime.utcnow().isoformat()},
            {'sender': 'ai', 'content': 'I\'m concerned...', 'timestamp': datetime.utcnow().isoformat()}
        ],
        crisis_flags=[
            {'timestamp': datetime.utcnow().isoformat(), 'risk_score': 0.9}
        ],
        escalated=True
    )
    db_session.add(conversation)
    db_session.commit()
    
    return conversation

@pytest.fixture
def test_volunteer_conversation(db_session, test_user, test_volunteer):
    """Create a test conversation with volunteer"""
    from app.models.volunteer import Volunteer
    volunteer = Volunteer.query.filter_by(user_id=test_volunteer.user_id).first()
    
    conversation = Conversation(
        user_id=test_user.user_id,
        session_id=str(uuid.uuid4()),
        conversation_type='volunteer',
        status='active',
        volunteer_id=volunteer.volunteer_id if volunteer else None,
        messages=[
            {'sender': 'user', 'content': 'I need help', 'timestamp': datetime.utcnow().isoformat()},
            {'sender': 'volunteer', 'content': 'I\'m here for you', 'timestamp': datetime.utcnow().isoformat()}
        ]
    )
    db_session.add(conversation)
    db_session.commit()
    
    return conversation