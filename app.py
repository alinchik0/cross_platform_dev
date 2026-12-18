"""Writer's Map — application entry point.

Run with:  python app.py
Serves the local development server at http://localhost:5000.
"""

import os
from typing import Optional

from flask import Flask, jsonify
from sqlalchemy import text

import models  # noqa: F401  (registers all tables on db.metadata for Alembic)
from config import config_by_name
from extensions import db, migrate
from routes import register_blueprints

def create_app(config_name: Optional[str] = None) -> Flask:
    """Application factory.

    Args:
        config_name: One of 'development', 'testing', 'production'.
            Falls back to the WRITERS_MAP_CONFIG env var, then
            'development' for the single-command local workflow.

    Returns:
        Flask: A fully configured application instance.
    """
    if config_name is None:
        config_name = os.environ.get("WRITERS_MAP_CONFIG", "development")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_by_name[config_name])

    _ensure_local_directories(app)

    db.init_app(app)
    migrate.init_app(app, db)
    register_blueprints(app)

    _register_cli(app)
    _register_error_handlers(app)

    # Health check endpoint for Kubernetes readiness/liveness probes
    @app.route("/healthz")
    def health_check():
        try:
            # Test database connection pool and connectivity (SQLAlchemy 2.0 compatible)
            db.session.execute(text("SELECT 1"))
            return jsonify({"status": "healthy", "database": "connected"}), 200
        except Exception as e:
            app.logger.error(f"Database health check failed: {e}")
            return jsonify({"status": "unhealthy", "database": str(e)}), 500

    return app

def _ensure_local_directories(app: Flask) -> None:
    """Create the instance and upload folders if they do not exist yet."""
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

def _register_cli(app: Flask) -> None:
    """Register custom ``flask`` CLI commands."""

    @app.cli.command("init-db")
    def init_db_command() -> None:
        """Create all tables directly from model metadata (dev shortcut)."""
        db.create_all()
        print("Database tables created.")

    @app.cli.command("reset-db")
    def reset_db_command() -> None:
        """Drop and recreate all tables. Destroys all local data."""
        db.drop_all()
        db.create_all()
        print("Database reset: all tables recreated.")

def _register_error_handlers(app: Flask) -> None:
    """Install standardized JSON error responses."""

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad request"}), 400

    @app.errorhandler(413)
    def payload_too_large(error):
        return jsonify({"error": "File exceeds the 50MB upload limit"}), 413

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        app.logger.exception("Unhandled server error")
        return jsonify({"error": "Internal server error"}), 500

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=app.config["DEBUG"])