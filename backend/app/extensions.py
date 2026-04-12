"""
Third-party extensions initialization
"""
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt
from flask_marshmallow import Marshmallow
from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_socketio import SocketIO

# Temporarily comment out Marshmallow
# from flask_marshmallow import Marshmallow

db = SQLAlchemy()
jwt = JWTManager()
bcrypt = Bcrypt()
ma = Marshmallow()
cache = Cache()
limiter = Limiter(key_func=get_remote_address)
socketio = SocketIO()

# Comment out Marshmallow initialization
# ma = Marshmallow()

# JWT callbacks
@jwt.user_identity_loader
def user_identity_lookup(user):
    return user

@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    from app.models.user import User
    identity = jwt_data["sub"]
    return User.query.filter_by(user_id=identity).one_or_none()

# Export all extensions
__all__ = ['db', 'jwt', 'bcrypt', 'ma', 'cache', 'limiter', 'socketio']