"""
Crisis Detection Service - Detect and handle crisis situations
"""
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy import desc

from app.extensions import db
from app.models.crisis_alert import CrisisAlert
from app.models.user import User
from app.models.conversation import Conversation
from app.services.notification_service import NotificationService
from app.utils.logger import get_logger
from app.constants.crisis_levels import CrisisLevel

logger = get_logger(__name__)

class CrisisDetectionService:
    """Service for detecting and managing crisis situations"""

    def __init__(self):
        self.notification_service = NotificationService()
        
        # Crisis keywords with weights
        self.crisis_keywords = {
            # Critical (weight 1.0)
            'suicide': 1.0, 'kill myself': 1.0, 'end my life': 1.0,
            'want to die': 1.0, 'no reason to live': 1.0, 'better off dead': 1.0,
            
            # High (weight 0.8)
            'hurt myself': 0.8, 'self harm': 0.8, 'can\'t go on': 0.8,
            'give up': 0.8, 'hopeless': 0.8, 'worthless': 0.8,
            
            # Medium (weight 0.6)
            'no one cares': 0.6, 'want to sleep forever': 0.6,
            'nothing matters': 0.6, 'trapped': 0.6,
            
            # Low (weight 0.4)
            'depressed': 0.4, 'anxious': 0.4, 'overwhelmed': 0.4,
            'can\'t handle': 0.4, 'stressed out': 0.4
        }
        
        # Risk thresholds
        self.thresholds = {
            'low': 0.3,
            'medium': 0.5,
            'high': 0.7,
            'critical': 0.85
        }

    def detect(self, text: str, sentiment: Dict = None) -> Dict[str, Any]:
        """Detect crisis from text"""
        text_lower = text.lower()
        
        # 1. Keyword matching
        keyword_score = self._keyword_matching(text_lower)
        
        # 2. Sentiment-based score
        sentiment_score = 0
        if sentiment:
            sentiment_score = self._sentiment_based_score(sentiment)
        
        # Combine scores
        combined_score = (keyword_score * 0.7) + (sentiment_score * 0.3)
        
        # Determine risk level
        risk_level = self._get_risk_level(combined_score)
        
        return {
            'is_crisis': combined_score >= self.thresholds['medium'],
            'risk_score': round(combined_score, 3),
            'risk_level': risk_level,
            'keyword_score': round(keyword_score, 3),
            'sentiment_score': round(sentiment_score, 3),
            'matched_keywords': self._get_matched_keywords(text_lower)
        }

    def _keyword_matching(self, text: str) -> float:
        """Calculate score based on crisis keywords"""
        max_score = 0
        for keyword, weight in self.crisis_keywords.items():
            if keyword in text:
                max_score = max(max_score, weight)
        return max_score

    def _sentiment_based_score(self, sentiment: Dict) -> float:
        """Calculate crisis score from sentiment"""
        score = sentiment.get('score', 0)
        label = sentiment.get('label', 'neutral')
        
        if label == 'negative':
            return max(0, min(1, -score / 2))
        elif label == 'positive':
            return 0
        else:
            return 0.1

    def _get_risk_level(self, score: float) -> str:
        """Get risk level from score"""
        if score >= self.thresholds['critical']:
            return 'critical'
        elif score >= self.thresholds['high']:
            return 'high'
        elif score >= self.thresholds['medium']:
            return 'medium'
        else:
            return 'low'

    def _get_matched_keywords(self, text: str) -> List[str]:
        """Get keywords that matched"""
        matched = []
        for keyword in self.crisis_keywords:
            if keyword in text:
                matched.append(keyword)
        return matched

    def create_alert(self, user_id: int, source: str, risk_score: float,
                     context: Dict = None) -> Dict[str, Any]:
        """Create a crisis alert"""
        try:
            alert = CrisisAlert(
                user_id=user_id,
                detection_method=source,
                risk_score=risk_score,
                context=context or {},
                trigger_keywords=self._get_matched_keywords(context.get('message', '')) if context else []
            )
            
            db.session.add(alert)
            db.session.commit()
            
            logger.warning(f"Crisis alert created for user {user_id}: {alert.alert_reference}")
            
            # Auto-escalate based on risk level
            if alert.risk_level in ['high', 'critical']:
                self.escalate_alert(alert.alert_id, user_id)
            
            return {
                'success': True,
                'alert_id': alert.alert_id,
                'alert_reference': alert.alert_reference,
                'risk_level': alert.risk_level
            }
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to create crisis alert: {str(e)}")
            return {'success': False, 'error': str(e)}

    def escalate_alert(self, alert_id: int, user_id: int,
                       volunteer_id: int = None, notes: str = None) -> Dict[str, Any]:
        """Escalate crisis alert to volunteer"""
        try:
            alert = CrisisAlert.query.get(alert_id)
            if not alert:
                return {'success': False, 'error': 'Alert not found'}
            
            # Find available volunteer if not specified
            if not volunteer_id:
                from app.models.volunteer import Volunteer
                volunteer = Volunteer.query.filter_by(is_online=True, status='active').first()
                if volunteer:
                    volunteer_id = volunteer.volunteer_id
            
            alert.escalate_to_volunteer(volunteer_id, notes)
            
            # Send notification to volunteer
            if volunteer_id:
                self.notification_service.send_crisis_alert(
                    alert_id=alert_id,
                    volunteer_id=volunteer_id,
                    risk_level=alert.risk_level,
                    user_id=user_id
                )
            
            logger.info(f"Crisis alert {alert.alert_reference} escalated to volunteer {volunteer_id}")
            
            return {
                'success': True,
                'alert': alert.to_dict()
            }
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to escalate crisis alert: {str(e)}")
            return {'success': False, 'error': str(e)}

    def resolve_alert(self, alert_id: int, user_id: int,
                      notes: str = None, outcome: str = 'resolved') -> Dict[str, Any]:
        """Mark crisis alert as resolved"""
        try:
            alert = CrisisAlert.query.get(alert_id)
            if not alert:
                return {'success': False, 'error': 'Alert not found'}
            
            alert.mark_resolved(method='volunteer', notes=notes)
            
            logger.info(f"Crisis alert {alert.alert_reference} resolved with outcome: {outcome}")
            
            return {
                'success': True,
                'alert': alert.to_dict()
            }
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to resolve crisis alert: {str(e)}")
            return {'success': False, 'error': str(e)}

    def get_user_alerts(self, user_id: int, page: int = 1,
                        per_page: int = 20) -> Dict[str, Any]:
        """Get user's crisis alerts"""
        try:
            paginated = CrisisAlert.query.filter_by(
                user_id=user_id
            ).order_by(desc(CrisisAlert.detected_at)).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return {
                'success': True,
                'alerts': [a.to_dict() for a in paginated.items],
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': paginated.total,
                    'pages': paginated.pages
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get user alerts: {str(e)}")
            return {'success': False, 'error': str(e)}

    def get_alert(self, alert_id: int, user_id: int = None) -> Dict[str, Any]:
        """Get specific crisis alert"""
        try:
            query = CrisisAlert.query.filter_by(alert_id=alert_id)
            if user_id:
                query = query.filter_by(user_id=user_id)
            
            alert = query.first()
            if not alert:
                return {'success': False, 'error': 'Alert not found'}
            
            return {
                'success': True,
                'alert': alert.to_dict()
            }
            
        except Exception as e:
            logger.error(f"Failed to get alert: {str(e)}")
            return {'success': False, 'error': str(e)}

    def get_volunteer_alerts(self, volunteer_id: int, status: str = None,
                             page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """Get alerts assigned to volunteer"""
        try:
            query = CrisisAlert.query.filter_by(volunteer_id=volunteer_id)
            
            if status == 'pending':
                query = query.filter_by(resolved=False)
            elif status == 'resolved':
                query = query.filter_by(resolved=True)
            
            paginated = query.order_by(desc(CrisisAlert.detected_at)).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return {
                'success': True,
                'alerts': [a.to_dict() for a in paginated.items],
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': paginated.total,
                    'pages': paginated.pages
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get volunteer alerts: {str(e)}")
            return {'success': False, 'error': str(e)}

    def accept_alert(self, alert_id: int, volunteer_id: int) -> Dict[str, Any]:
        """Accept a crisis alert assignment"""
        try:
            alert = CrisisAlert.query.get(alert_id)
            if not alert:
                return {'success': False, 'error': 'Alert not found'}
            
            if alert.volunteer_id != volunteer_id:
                return {'success': False, 'error': 'Not assigned to you'}
            
            # Record acceptance
            alert.metadata['accepted_at'] = datetime.utcnow().isoformat()
            db.session.commit()
            
            return {
                'success': True,
                'alert': alert.to_dict()
            }
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to accept alert: {str(e)}")
            return {'success': False, 'error': str(e)}

    def get_safety_plan(self, user_id: int) -> Dict[str, Any]:
        """Get user's safety plan"""
        try:
            user = User.query.get(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            safety_plan = user.metadata.get('safety_plan', {})
            
            return {
                'success': True,
                'safety_plan': safety_plan
            }
            
        except Exception as e:
            logger.error(f"Failed to get safety plan: {str(e)}")
            return {'success': False, 'error': str(e)}

    def create_safety_plan(self, user_id: int, data: Dict) -> Dict[str, Any]:
        """Create or update safety plan"""
        try:
            user = User.query.get(user_id)
            if not user:
                return {'success': False, 'error': 'User not found'}
            
            if 'safety_plan' not in user.metadata:
                user.metadata['safety_plan'] = {}
            
            user.metadata['safety_plan'].update({
                'warning_signs': data.get('warning_signs', []),
                'coping_strategies': data.get('coping_strategies', []),
                'social_contacts': data.get('social_contacts', []),
                'professional_contacts': data.get('professional_contacts', []),
                'safe_environments': data.get('safe_environments', []),
                'reason_to_live': data.get('reason_to_live', []),
                'restrictions': data.get('restrictions', []),
                'emergency_plan': data.get('emergency_plan', {}),
                'updated_at': datetime.utcnow().isoformat()
            })
            
            db.session.commit()
            
            return {
                'success': True,
                'safety_plan': user.metadata['safety_plan']
            }
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Failed to create safety plan: {str(e)}")
            return {'success': False, 'error': str(e)}