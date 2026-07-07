import os
from flask import Flask, jsonify
from flask_cors import CORS
from .config import Config
from .repositories.db import init_db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for configured frontend origins.
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config.get('CORS_ORIGINS', [])}},
        supports_credentials=True
    )

    init_db(app)

    from .controllers.auth_controller import auth_bp
    from .controllers.courses_controller import courses_bp
    from .controllers.colleges_controller import colleges_bp
    from .controllers.cost_controller import cost_bp
    from .controllers.sync_user_controller import sync_user_bp
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(courses_bp, url_prefix='/api')
    app.register_blueprint(colleges_bp, url_prefix='/api')
    app.register_blueprint(cost_bp, url_prefix='/api')
    app.register_blueprint(sync_user_bp, url_prefix='/api')

    @app.route('/')
    def index():
        return jsonify({"message": "StepBeyond API", "status": "running"})

    return app
