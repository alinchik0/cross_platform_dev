# routes/__init__.py
"""Blueprint registry.

Modules are intentionally thin during Phase 1/2; they are populated in
Phase 3 (API Layer). ``register_blueprints`` keeps app.py free of imports
for each route module.
"""

from flask import Flask


def register_blueprints(app: Flask) -> None:
	"""Attach all domain blueprints to the application.

    Args:
        app: The fully configured Flask application instance.
    """
	from routes.categories import categories_bp
	from routes.export import export_bp
	from routes.frontend import frontend_bp
	from routes.notes import notes_bp
	from routes.projects import projects_bp
	from routes.upload import upload_bp

	# Frontend routes (no url_prefix)
	app.register_blueprint(frontend_bp)

	# API routes
	app.register_blueprint(projects_bp, url_prefix="/api/projects")
	app.register_blueprint(notes_bp, url_prefix="/api")
	app.register_blueprint(categories_bp, url_prefix="/api")
	app.register_blueprint(export_bp, url_prefix="/api/export")
	app.register_blueprint(upload_bp, url_prefix="/api")