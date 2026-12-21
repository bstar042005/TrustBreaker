
from flask import Flask
from flask_cors import CORS

from app.routes.health import health_bp
from app.routes.failures import failures_bp
from app.routes.executions import executions_bp


def create_app():
    app = Flask(__name__)
    CORS(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(failures_bp)
    app.register_blueprint(executions_bp)

    return app
