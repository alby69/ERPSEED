from flask_caching import Cache
from flask_jwt_extended import JWTManager
from flask_marshmallow import Marshmallow
from flask_migrate import Migrate
from flask_smorest import Api
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()
# Use threading async mode instead of eventlet (ADR 0009 - F-14)
# threading mode does not require monkey-patching and is production-viable
socketio = SocketIO(async_mode="threading")
api = Api()
ma = Marshmallow()
cache = Cache() # Initialize Flask-Caching
