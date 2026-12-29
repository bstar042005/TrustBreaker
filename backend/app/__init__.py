import logging
from flask import Flask
from flask_cors import CORS

from app.routes.health import health_bp
from app.routes.failures import failures_bp
from app.routes.executions import executions_bp
from app.routes.api import api_bp
from app.utils.database import connect_db

logger = logging.getLogger(__name__)


def create_app(init_db=True, db_connector=None):
    app = Flask(__name__)
    CORS(app)

    if init_db:
        connector = db_connector or connect_db
        try:
            connector()
        except Exception:
            logger.exception("Database initialization failed during app startup")
            raise

    app.register_blueprint(health_bp)
    app.register_blueprint(failures_bp)
    app.register_blueprint(executions_bp)
    app.register_blueprint(api_bp)

    return app
