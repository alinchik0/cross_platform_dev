"""Note model — the central content unit of Writer's Map."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from extensions import db
from models.association import note_links, note_tags


def utcnow() -> datetime:
    """Return a timezone-aware UTC timestamp used as column default.

    Returns:
        datetime: Current UTC time with tzinfo set.
    """
    return datetime.now(timezone.utc)


class Note(db.Model):
    """A single rich-text note belonging to one project (FR-NC-03).

    ``content`` stores sanitized HTML produced by the WYSIWYG editor;
    it is nullable because notes can be created before drafting begins.
    The auto-save cycle (FR-TE-02) issues PUT updates that bump
    ``updated_at`` via the ORM's onupdate hook.
    """

    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # SET NULL: deleting a category leaves the note alive, uncategorized.
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    project: Mapped["Project"] = relationship(back_populates="notes")
    # No back_populates on Category.notes: without it, SQLAlchemy never
    # nulls the in-session relationship attribute and relies purely on
    # the DB's ON DELETE SET NULL. expire_on_commit then refreshes reads.
    category: Mapped["Category | None"] = relationship(
        "Category", foreign_keys=[category_id], overlaps="notes"
    )
    attachments: Mapped[list["Attachment"]] = relationship(
        back_populates="note",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    tags: Mapped[list["Tag"]] = relationship(
        secondary=note_tags,
        back_populates="notes",
    )

    # Self-referential links (FR-NC-05). Both directions use viewonly so
    # SQLAlchemy never tries to write the same junction table twice;
    # mutation goes through explicit insert/delete on note_links.
    linked_notes: Mapped[list["Note"]] = relationship(
        "Note",
        secondary=note_links,
        primaryjoin=id == note_links.c.source_note_id,
        secondaryjoin=id == note_links.c.target_note_id,
        viewonly=True,
    )
    backlinked_notes: Mapped[list["Note"]] = relationship(
        "Note",
        secondary=note_links,
        primaryjoin=id == note_links.c.target_note_id,
        secondaryjoin=id == note_links.c.source_note_id,
        viewonly=True,
    )

    def __repr__(self) -> str:
        return f"<Note id={self.id} title={self.title!r} project_id={self.project_id}>"

    def to_dict(self, include_content: bool = False) -> dict:
        """Serialize the note for JSON API responses.

        Args:
            include_content: When False, omit the potentially large HTML
                body (list views only need metadata and a preview).

        Returns:
            dict: Plain-data representation of the note.
        """
        payload = {
            "id": self.id,
            "project_id": self.project_id,
            "category_id": self.category_id,
            "title": self.title,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "tags": [tag.name for tag in self.tags],
            "linked_note_ids": [note.id for note in self.linked_notes],
        }
        if include_content:
            payload["content"] = self.content
            payload["attachments"] = [att.to_dict() for att in self.attachments]
        return payload
