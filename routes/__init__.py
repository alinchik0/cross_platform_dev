# routes/__init__.py
from flask import Flask
from routes.api import api_bp
from routes.frontend import frontend_bp


def register_blueprints(app: Flask):
    """Register all blueprints with the Flask app."""
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(frontend_bp, url_prefix='')