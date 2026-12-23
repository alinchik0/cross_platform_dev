"""Environment configuration for the Writer's Map application.

Values here mirror the constraints defined in 04-FRD.md (media limits,
auto-save interval) and 05-NFR.md (upload validation, data locality).
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


def get_database_uri() -> str:
    """Determine database URI based on environment variables."""
    postgres_user = os.environ.get("POSTGRES_USER")
    postgres_password = os.environ.get("POSTGRES_PASSWORD")
    postgres_host = os.environ.get("POSTGRES_HOST")
    postgres_port = os.environ.get("POSTGRES_PORT", "5432")
    postgres_db = os.environ.get("POSTGRES_DB", "writers_map")

    # If PostgreSQL credentials are provided, use PostgreSQL
    if postgres_user and postgres_password and postgres_host:
        return f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:{postgres_port}/{postgres_db}"

    # Fallback to SQLite for local development (backward compatibility)
    return f"sqlite:///{(INSTANCE_DIR / 'writers_map.db').as_posix()}"


def get_engine_options() -> dict:
    """Return connection pool settings for PostgreSQL, empty for SQLite."""
    postgres_user = os.environ.get("POSTGRES_USER")
    postgres_password = os.environ.get("POSTGRES_PASSWORD")
    postgres_host = os.environ.get("POSTGRES_HOST")

    if postgres_user and postgres_password and postgres_host:
        return {
            "pool_size": 10,
            "max_overflow": 20,
            "pool_timeout": 30,
            "pool_recycle": 1800,  # Recycle connections every 30 minutes to prevent stale connections
        }
    return {}


class Config:
    """Base configuration shared by all environments."""

    SECRET_KEY = os.environ.get("WRITERS_MAP_SECRET_KEY", "writers-map-local-development-key")

    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_ENGINE_OPTIONS = get_engine_options()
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

    # Observability
    JAEGER_ENDPOINT = os.environ.get("JAEGER_ENDPOINT", "http://jaeger-collector.monitoring.svc.cluster.local:4318")


class DevelopmentConfig(Config):
    """Local development settings with verbose errors and auto-reload."""
    DEBUG = True


class TestingConfig(Config):
    """Isolated in-memory database so tests never touch developer data."""
    TESTING = True
    # Force SQLite for testing to keep tests fast and isolated
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Hardened settings; relies on PostgreSQL via environment variables."""
    DEBUG = False
    TESTING = False


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}