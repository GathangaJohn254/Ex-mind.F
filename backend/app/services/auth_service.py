"""
Authentication Service
"""
from datetime import datetime, timedelta
import secrets
from flask_jwt_extended import create_access_token, create_refresh_token
from app.extensions import db
from app.models.user import User
from app.models.audit_log import AuditLog
from app.utils.validators import validate_email, validate_password
from app.utils.security import hash_token, verify_token
from app.utils.logger import get_logger
from app.constants.error_codes import ErrorCodes

logger = get_logger(__name__)

class AuthService:
    """Service for authentication operations"""

    def register_user(self, data):
        """Register a new user"""
        try:
            email = data['email'].strip().lower()
            password = data['password']
            first_name = data['first_name'].strip()
            last_name = data['last_name'].strip()

            # Validate email
            is_valid, validated_email = validate_email(email)
            if not is_valid:
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_EMAIL,
                    'message': 'Invalid email address',
                    'status_code': 400
                }

            # Validate password
            is_valid, password_errors = validate_password(password)
            if not is_valid:
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_PASSWORD,
                    'message': 'Password validation failed',
                    'errors': password_errors,
                    'status_code': 400
                }

            # Check if user exists
            existing_user = User.query.filter_by(email=validated_email).first()
            if existing_user:
                return {
                    'success': False,
                    'error': ErrorCodes.USER_ALREADY_EXISTS,
                    'message': 'Email already registered',
                    'status_code': 409
                }

            # Create user
            user = User(
                email=validated_email,
                first_name=first_name,
                last_name=last_name,
                phone=data.get('phone'),
                date_of_birth=data.get('date_of_birth'),
                gender=data.get('gender')
            )
            user.set_password(password)

            # Generate verification token
            verification_token = secrets.token_urlsafe(32)
            user.metadata = {
                'verification_token': verification_token,
                'verification_token_expires': (datetime.utcnow() + timedelta(days=7)).isoformat()
            }

            db.session.add(user)
            db.session.commit()

            # Create profile
            from app.models.profile import Profile
            profile = Profile(user_id=user.user_id)
            db.session.add(profile)
            db.session.commit()

            # Create preferences
            from app.models.user_preference import UserPreference
            prefs = UserPreference(user_id=user.user_id)
            db.session.add(prefs)
            db.session.commit()

            # Log registration
            audit = AuditLog(
                user_id=user.user_id,
                action='user_register',
                ip_address=data.get('ip_address')
            )
            db.session.add(audit)
            db.session.commit()

            # Generate tokens
            tokens = {
                'access_token': create_access_token(identity=user.user_id),
                'refresh_token': create_refresh_token(identity=user.user_id)
            }

            logger.info(f"User registered: {user.email}")

            return {
                'success': True,
                'user': user.to_dict(),
                'tokens': tokens,
                'verification_token': verification_token
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Registration error: {str(e)}")
            return {
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'Registration failed',
                'status_code': 500
            }

    def login_user(self, email, password):
        """Login user"""
        try:
            email = email.strip().lower()

            # Find user
            user = User.query.filter_by(email=email).first()
            if not user:
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_CREDENTIALS,
                    'message': 'Invalid email or password',
                    'status_code': 401
                }

            # Check if user is active
            if not user.is_active:
                return {
                    'success': False,
                    'error': ErrorCodes.ACCOUNT_LOCKED,
                    'message': 'Account is disabled. Contact support.',
                    'status_code': 403
                }

            # Check password
            if not user.check_password(password):
                # Log failed attempt
                self._record_failed_attempt(user.user_id)
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_CREDENTIALS,
                    'message': 'Invalid email or password',
                    'status_code': 401
                }

            # Update last login
            user.update_last_login()

            # Generate tokens
            tokens = {
                'access_token': create_access_token(identity=user.user_id),
                'refresh_token': create_refresh_token(identity=user.user_id)
            }

            # Log login
            audit = AuditLog(
                user_id=user.user_id,
                action='user_login',
                ip_address=None
            )
            db.session.add(audit)
            db.session.commit()

            logger.info(f"User logged in: {user.email}")

            return {
                'success': True,
                'user': user.to_dict(),
                'tokens': tokens
            }

        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return {
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'Login failed',
                'status_code': 500
            }

    def _record_failed_attempt(self, user_id):
        """Record failed login attempt"""
        from app.models.user import User
        user = User.query.get(user_id)
        if user:
            if 'failed_attempts' not in user.metadata:
                user.metadata['failed_attempts'] = 0
            user.metadata['failed_attempts'] += 1
            user.metadata['last_failed_attempt'] = datetime.utcnow().isoformat()
            db.session.commit()

    def verify_email(self, token):
        """Verify user email with token"""
        try:
            user = User.query.filter(
                User.metadata['verification_token'].astext == token
            ).first()

            if not user:
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_TOKEN,
                    'message': 'Invalid verification token',
                    'status_code': 400
                }

            # Check if token expired
            expires = user.metadata.get('verification_token_expires')
            if expires and datetime.fromisoformat(expires) < datetime.utcnow():
                return {
                    'success': False,
                    'error': ErrorCodes.EXPIRED_TOKEN,
                    'message': 'Verification token expired',
                    'status_code': 400
                }

            # Verify user
            user.is_verified = True
            user.email_verified_at = datetime.utcnow()
            user.metadata.pop('verification_token', None)
            user.metadata.pop('verification_token_expires', None)
            db.session.commit()

            logger.info(f"Email verified: {user.email}")

            return {
                'success': True,
                'message': 'Email verified successfully'
            }

        except Exception as e:
            logger.error(f"Email verification error: {str(e)}")
            return {
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'Verification failed',
                'status_code': 500
            }

    def resend_verification(self, email):
        """Resend verification email"""
        try:
            user = User.query.filter_by(email=email).first()

            if not user:
                return {
                    'success': False,
                    'error': ErrorCodes.USER_NOT_FOUND,
                    'message': 'User not found',
                    'status_code': 404
                }

            if user.is_verified:
                return {
                    'success': False,
                    'error': ErrorCodes.ALREADY_VERIFIED,
                    'message': 'Email already verified',
                    'status_code': 400
                }

            # Generate new token
            new_token = secrets.token_urlsafe(32)
            user.metadata['verification_token'] = new_token
            user.metadata['verification_token_expires'] = (datetime.utcnow() + timedelta(days=7)).isoformat()
            db.session.commit()

            logger.info(f"Verification email resent to: {user.email}")

            return {
                'success': True,
                'token': new_token
            }

        except Exception as e:
            logger.error(f"Resend verification error: {str(e)}")
            return {
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'Failed to resend verification',
                'status_code': 500
            }

    def forgot_password(self, email):
        """Request password reset"""
        try:
            user = User.query.filter_by(email=email).first()

            if not user:
                # Don't reveal if user exists
                return {
                    'success': True,
                    'message': 'If the email exists, a reset link will be sent'
                }

            # Generate reset token
            reset_token = secrets.token_urlsafe(32)
            user.metadata['reset_token'] = reset_token
            user.metadata['reset_token_expires'] = (datetime.utcnow() + timedelta(hours=24)).isoformat()
            db.session.commit()

            logger.info(f"Password reset requested for: {user.email}")

            return {
                'success': True,
                'token': reset_token
            }

        except Exception as e:
            logger.error(f"Forgot password error: {str(e)}")
            return {
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'Password reset request failed',
                'status_code': 500
            }

    def reset_password(self, token, new_password):
        """Reset password with token"""
        try:
            user = User.query.filter(
                User.metadata['reset_token'].astext == token
            ).first()

            if not user:
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_TOKEN,
                    'message': 'Invalid reset token',
                    'status_code': 400
                }

            # Check if token expired
            expires = user.metadata.get('reset_token_expires')
            if expires and datetime.fromisoformat(expires) < datetime.utcnow():
                return {
                    'success': False,
                    'error': ErrorCodes.EXPIRED_TOKEN,
                    'message': 'Reset token expired',
                    'status_code': 400
                }

            # Validate new password
            is_valid, errors = validate_password(new_password)
            if not is_valid:
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_PASSWORD,
                    'message': 'Password validation failed',
                    'errors': errors,
                    'status_code': 400
                }

            # Update password
            user.set_password(new_password)
            user.metadata.pop('reset_token', None)
            user.metadata.pop('reset_token_expires', None)
            db.session.commit()

            logger.info(f"Password reset for: {user.email}")

            return {
                'success': True,
                'message': 'Password reset successfully'
            }

        except Exception as e:
            logger.error(f"Reset password error: {str(e)}")
            return {
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'Password reset failed',
                'status_code': 500
            }

    def change_password(self, user_id, current_password, new_password):
        """Change user password"""
        try:
            user = User.query.get(user_id)

            if not user:
                return {
                    'success': False,
                    'error': ErrorCodes.USER_NOT_FOUND,
                    'message': 'User not found',
                    'status_code': 404
                }

            # Verify current password
            if not user.check_password(current_password):
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_CREDENTIALS,
                    'message': 'Current password is incorrect',
                    'status_code': 401
                }

            # Validate new password
            is_valid, errors = validate_password(new_password)
            if not is_valid:
                return {
                    'success': False,
                    'error': ErrorCodes.INVALID_PASSWORD,
                    'message': 'Password validation failed',
                    'errors': errors,
                    'status_code': 400
                }

            # Update password
            user.set_password(new_password)
            db.session.commit()

            logger.info(f"Password changed for user: {user.email}")

            return {
                'success': True,
                'message': 'Password changed successfully'
            }

        except Exception as e:
            logger.error(f"Change password error: {str(e)}")
            return {
                'success': False,
                'error': ErrorCodes.INTERNAL_ERROR,
                'message': 'Password change failed',
                'status_code': 500
            }

    def blacklist_token(self, jti):
        """Blacklist JWT token"""
        from app.models.token_blacklist import TokenBlacklist

        token = TokenBlacklist(jti=jti, blacklisted_at=datetime.utcnow())
        db.session.add(token)
        db.session.commit()

    def get_user_by_id(self, user_id):
        """Get user by ID"""
        user = User.query.get(user_id)

        if not user:
            return {
                'success': False,
                'error': ErrorCodes.USER_NOT_FOUND,
                'message': 'User not found',
                'status_code': 404
            }

        return {
            'success': True,
            'user': user.to_dict()
        }