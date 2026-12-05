"""Environment configuration for the Writer's Map application.

Values here mirror the constraints defined in 04-FRD.md (media limits,
auto-save interval) and 05-NFR.md (upload validation, data locality).
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


class Config:
    """Base configuration shared by all environments."""

    SECRET_KEY = "writers-map-local-development-key"

    # Data locality (NFR-SEC-01): SQLite lives inside Flask's instance folder.
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{(INSTANCE_DIR / 'writers_map.db').as_posix()}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Media attachments (FR-MA-01..04, NFR-SEC-02).
    UPLOAD_FOLDER = str(BASE_DIR / "static" / "uploads")
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB per file
    ALLOWED_UPLOAD_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "mp3", "mp4"}
    ALLOWED_UPLOAD_MIME_TYPES = {
        "image/jpeg",
        "image/png",
        "image/gif",
        "audio/mpeg",
        "video/mp4",
    }

    # Auto-save cadence surfaced to the frontend via an API/bootstrap value.
    AUTO_SAVE_INTERVAL_SECONDS = 120


class DevelopmentConfig(Config):
    """Local development settings with verbose errors and auto-reload."""

    DEBUG = True


class TestingConfig(Config):
    """Isolated in-memory database so tests never touch developer data."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Hardened settings; SECRET_KEY must be overridden via environment."""

    DEBUG = False
    TESTING = False

    def __init__(self) -> None:
        import os

        super().__init__()
        self.SECRET_KEY = os.environ.get("WRITERS_MAP_SECRET_KEY", self.SECRET_KEY)


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
