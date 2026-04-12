"""
Test Crisis Detection Service
"""
import pytest
from app.services.crisis_detection_service import CrisisDetectionService

class TestCrisisDetectionService:
    """Test Crisis Detection Service"""

    @pytest.fixture
    def service(self):
        """Create crisis detection service instance"""
        return CrisisDetectionService()

    def test_detect_crisis_keywords(self, service):
        """Test crisis detection with keywords"""
        result = service.detect("I want to kill myself")
        assert result['is_crisis'] == True
        assert result['risk_score'] > 0.7
        assert 'kill myself' in result['matched_keywords']

    def test_detect_no_crisis(self, service):
        """Test detection with normal message"""
        result = service.detect("I'm feeling great today!")
        assert result['is_crisis'] == False
        assert result['risk_score'] < 0.3

    def test_detect_with_sentiment(self, service):
        """Test detection with sentiment analysis"""
        sentiment = {'label': 'negative', 'score': -0.8}
        result = service.detect("I'm feeling really sad today", sentiment)
        assert result['risk_score'] > 0

    def test_get_risk_level(self, service):
        """Test risk level determination"""
        assert service._get_risk_level(0.2) == 'low'
        assert service._get_risk_level(0.4) == 'medium'
        assert service._get_risk_level(0.6) == 'high'
        assert service._get_risk_level(0.9) == 'critical'

    def test_keyword_matching(self, service):
        """Test keyword matching"""
        score = service._keyword_matching("I feel hopeless and worthless")
        assert score >= 0.7

    def test_create_alert(self, service, db_session, test_user):
        """Test creating crisis alert"""
        result = service.create_alert(
            user_id=test_user.user_id,
            source='test',
            risk_score=0.8,
            context={'message': 'test message'}
        )
        
        assert result['success'] == True
        assert result['alert_id'] is not None
        assert result['risk_level'] == 'high' or result['risk_level'] == 'critical'