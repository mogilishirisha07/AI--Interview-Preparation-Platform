"""
extensions.py
-------------
Flask extension instances, created here (not in app.py) to avoid
circular imports between app.py, models.py and routes/*.py.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "warning"
