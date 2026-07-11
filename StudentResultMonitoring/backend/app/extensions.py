"""
Shared Flask extension instances.
Declared here (instead of inside __init__.py) to avoid circular imports
between models.py, routes/*.py, and the application factory.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_cors import CORS

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()
cors = CORS()

login_manager.login_view = "auth.login_page"
login_manager.session_protection = "strong"
