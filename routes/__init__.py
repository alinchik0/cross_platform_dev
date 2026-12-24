"""Blueprint registry."""

from flask import Flask

def register_blueprints(app: Flask) -> None:
    """Attach all domain blueprints to the application."""
    from routes.categories import categories_bp
    from routes.export import export_bp
    from routes.frontend import frontend_bp
    from routes.notes import notes_bp
    from routes.projects import projects_bp
    from routes.upload import upload_bp
    from routes.note_map import note_map_bp

    app.register_blueprint(frontend_bp)
    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(notes_bp, url_prefix="/api")
    app.register_blueprint(categories_bp, url_prefix="/api")
    app.register_blueprint(export_bp, url_prefix="/api/export")
    app.register_blueprint(upload_bp, url_prefix="/api")
    app.register_blueprint(note_map_bp)