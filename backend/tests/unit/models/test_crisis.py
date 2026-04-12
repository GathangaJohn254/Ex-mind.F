"""
Test Crisis Alert Model
"""
import pytest
from datetime import datetime, timedelta
from app.models.crisis_alert import CrisisAlert

class TestCrisisAlertModel:
    """Test Crisis Alert Model"""

    def test_create_crisis_alert(self, db_session, test_user):
        """Test creating a crisis alert"""
        alert = CrisisAlert(
            user_id=test_user.user_id,
            detection_method='ai',
            risk_score=0.85
        )
        db_session.add(alert)
        db_session.commit()
        
        assert alert.alert_id is not None
        assert alert.alert_reference is not None
        assert alert.risk_score == 0.85
        assert alert.risk_level == 'critical'

    def test_generate_alert_reference(self, db_session, test_user):
        """Test alert reference generation"""
        alert = CrisisAlert(user_id=test_user.user_id, risk_score=0.7)
        alert.generate_alert_reference()
        
        assert alert.alert_reference is not None
        assert alert.alert_reference.startswith('CRS')

    def test_set_risk_level(self, db_session, test_user):
        """Test risk level setting"""
        alert_low = CrisisAlert(user_id=test_user.user_id, risk_score=0.2)
        alert_low.set_risk_level()
        assert alert_low.risk_level == 'low'
        
        alert_medium = CrisisAlert(user_id=test_user.user_id, risk_score=0.5)
        alert_medium.set_risk_level()
        assert alert_medium.risk_level == 'medium'
        
        alert_high = CrisisAlert(user_id=test_user.user_id, risk_score=0.75)
        alert_high.set_risk_level()
        assert alert_high.risk_level == 'high'
        
        alert_critical = CrisisAlert(user_id=test_user.user_id, risk_score=0.9)
        alert_critical.set_risk_level()
        assert alert_critical.risk_level == 'critical'

    def test_escalate_to_volunteer(self, db_session, test_user, test_volunteer):
        """Test escalating alert to volunteer"""
        from app.models.volunteer import Volunteer
        volunteer = Volunteer.query.filter_by(user_id=test_volunteer.user_id).first()
        
        alert = CrisisAlert(user_id=test_user.user_id, risk_score=0.8)
        db_session.add(alert)
        db_session.commit()
        
        alert.escalate_to_volunteer(volunteer.volunteer_id, 'Urgent')
        
        assert alert.escalated == True
        assert alert.escalation_method == 'volunteer'
        assert alert.volunteer_id == volunteer.volunteer_id
        assert alert.escalated_at is not None

    def test_mark_resolved(self, db_session, test_user):
        """Test marking alert as resolved"""
        alert = CrisisAlert(user_id=test_user.user_id, risk_score=0.6)
        db_session.add(alert)
        db_session.commit()
        
        alert.mark_resolved('volunteer', 'User safe')
        
        assert alert.resolved == True
        assert alert.resolution_method == 'volunteer'
        assert alert.resolution_notes == 'User safe'
        assert alert.resolved_at is not None

    def test_alert_to_dict(self, db_session, test_crisis_alert):
        """Test alert to dict conversion"""
        alert_dict = test_crisis_alert.to_dict()
        assert alert_dict['alert_id'] == test_crisis_alert.alert_id
        assert alert_dict['risk_score'] == test_crisis_alert.risk_score
        assert 'risk_level' in alert_dict