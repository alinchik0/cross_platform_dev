# app.py
import os
from flask import Flask, jsonify
from config import config_by_name
from extensions import db, migrate
import models  # noqa: F401 - Required to register tables with Alembic
from routes import register_blueprints


def _ensure_local_directories(app: Flask) -> None:
	"""Ensure required local directories exist."""
	os.makedirs(app.config["INSTANCE_DIR"], exist_ok=True)
	os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def _register_cli(app: Flask) -> None:
	"""Register custom CLI commands."""

	@app.cli.command("init-db")
	def init_db():
		"""Initialize the database."""
		db.create_all()
		print("Database initialized.")

	@app.cli.command("reset-db")
	def reset_db():
		"""Reset the database (drop and recreate)."""
		db.drop_all()
		db.create_all()
		print("Database reset.")


def _register_error_handlers(app: Flask) -> None:
	"""Register global error handlers returning JSON."""

	@app.errorhandler(400)
	def bad_request(error):
		return jsonify({"error": "Bad Request", "message": str(error)}), 400

	@app.errorhandler(404)
	def not_found(error):
		return jsonify({"error": "Not Found", "message": str(error)}), 404

	@app.errorhandler(413)
	def request_entity_too_large(error):
		return jsonify({"error": "Payload Too Large", "message": "File exceeds maximum allowed size."}), 413

	@app.errorhandler(500)
	def internal_error(error):
		db.session.rollback()
		return jsonify({"error": "Internal Server Error", "message": "An unexpected error occurred."}), 500


def create_app(config_name: str = "development") -> Flask:
	"""Application factory pattern."""
	app = Flask(__name__, instance_relative_config=True)

	# Load configuration
	app.config.from_object(config_by_name[config_name])

	# Ensure directories exist
	_ensure_local_directories(app)

	# Initialize extensions
	db.init_app(app)
	migrate.init_app(app, db)

	# Register blueprints
	register_blueprints(app)

	# Register CLI and error handlers
	_register_cli(app)
	_register_error_handlers(app)

	return app


if __name__ == "__main__":
	app = create_app()
	app.run(host="127.0.0.1", port=5000, debug=app.config["DEBUG"])