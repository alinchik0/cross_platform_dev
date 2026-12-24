"""Project model — top-level container for notes and categories."""
from __future__ import annotations
from datetime import datetime, timezone

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from extensions import db


def utcnow() -> datetime:
    """Return a timezone-aware UTC timestamp used as column default.

    Returns:
        datetime: Current UTC time with tzinfo set.
    """
    return datetime.now(timezone.utc)


class Project(db.Model):
    """A writing project (e.g. a novel or research paper).

    Deleting a project cascades to its notes and categories
    (FR-PM-04: cascade deletion to all associated data).
    """

    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    # delete-orphan ensures child rows are removed from the session when
    # detached, matching the database-level ON DELETE CASCADE.
    notes: Mapped[list["Note"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    categories: Mapped[list["Category"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Project id={self.id} title={self.title!r}>"

    def to_dict(self) -> dict:
        """Serialize the project for JSON API responses.

        Returns:
            dict: Plain-data representation of the project.
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
