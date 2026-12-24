"""Tag model — free-form labels shared across all projects' notes."""
from __future__ import annotations
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from extensions import db
from models.association import note_tags


class Tag(db.Model):
    """A reusable label attached to notes (FR-NC-04).

    Tags are global (not per-project); uniqueness on ``name`` prevents
    duplicate pills like "Plot" vs "plot" diverging into two rows —
    callers normalize case before lookup/creation.
    """

    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)

    notes: Mapped[list["Note"]] = relationship(
        secondary=note_tags,
        back_populates="tags",
    )

    def __repr__(self) -> str:
        return f"<Tag id={self.id} name={self.name!r}>"

    def to_dict(self) -> dict:
        """Serialize the tag for JSON API responses.

        Returns:
            dict: Plain-data representation of the tag.
        """
        return {"id": self.id, "name": self.name}
