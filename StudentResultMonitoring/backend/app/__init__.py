"""
Application factory for the Student Result Management System.
"""

import os
import logging
from logging.handlers import RotatingFileHandler

from flask import Flask
from flask_login import login_required

from app.config import config_by_name
from app.extensions import db, login_manager, bcrypt, cors


def create_app(env=None):
    env = env or os.getenv("FLASK_ENV", "production")
    app = Flask(__name__)
    app.config.from_object(config_by_name.get(env, config_by_name["production"]))

    # ---- Init extensions ----
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(app)

    _configure_logging(app)

    # ---- Register blueprints ----
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.results import results_bp
    from app.routes.metrics import metrics_bp, init_metrics

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(results_bp)
    app.register_blueprint(metrics_bp)

    init_metrics(app)

    # ---- User loader for Flask-Login ----
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ---- Simple health check for k8s liveness/readiness probes ----
    @app.route("/health")
    def health():
        return {"status": "ok"}, 200

    with app.app_context():
        db.create_all()

    return app


def _configure_logging(app):
    """Configure rotating file + console logging."""
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)

    handler = RotatingFileHandler(
        os.path.join(log_dir, "app.log"), maxBytes=1_000_000, backupCount=3
    )
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    handler.setFormatter(formatter)

    level = getattr(logging, app.config.get("LOG_LEVEL", "INFO"), logging.INFO)
    app.logger.setLevel(level)
    app.logger.addHandler(handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    app.logger.addHandler(console_handler)
