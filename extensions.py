"""Flask extension singletons.

Instances are created unbound so any module can import ``db`` without a
circular dependency on the application factory; they are attached to the
app inside ``create_app()``.
"""

from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()
migrate = Migrate()

@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:
    """Enforce FK constraints (CASCADE / SET NULL) on every SQLite session.

    SQLite compiles foreign keys but ignores them unless ``PRAGMA
    foreign_keys`` is enabled per connection — it defaults to OFF for
    backward compatibility, so ON DELETE behavior would silently no-op.

    This listener safely ignores non-SQLite connections (e.g., PostgreSQL).

    Args:
        dbapi_connection: Raw DBAPI connection being opened.
        connection_record: SQLAlchemy pool record (unused).
    """
    # Only apply PRAGMA to sqlite3 connections to avoid errors on PostgreSQL
    if dbapi_connection.__class__.__module__.startswith("sqlite3"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()