# app.py
import os
from flask import Flask
from routes import register_blueprints


def create_app(config_class=None):
    """Application factory pattern."""
    app = Flask(__name__,
                template_folder='templates',
                static_folder='static')

    # Load configuration
    if config_class:
        app.config.from_object(config_class)
    else:
        app.config.from_envvar('APP_SETTINGS', silent=True)

    # Register blueprints
    register_blueprints(app)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='localhost', port=5000)