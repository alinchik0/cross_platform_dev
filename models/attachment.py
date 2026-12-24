"""Attachment model — metadata for media files stored on the local disk."""

from __future__ import annotations
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from extensions import db



def utcnow() -> datetime:
    """Return a timezone-aware UTC timestamp used as column default.

    Returns:
        datetime: Current UTC time with tzinfo set.
    """
    return datetime.now(timezone.utc)


class Attachment(db.Model):
    """One uploaded media file bound to a note (FR-MA-01..03).

    The binary lives in ``static/uploads/``; only the relative path and
    validation metadata are persisted here (NFR-SEC-01 data locality).
    Deleting the parent note cascades the row via ON DELETE CASCADE.
    """

    __tablename__ = "attachments"

    id: Mapped[int] = mapped_column(primary_key=True)
    note_id: Mapped[int] = mapped_column(
        ForeignKey("notes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    # Coarse classification ('image' | 'audio' | 'video') drives the
    # inline preview vs HTML5 player decision in the note view.
    file_type: Mapped[str] = mapped_column(String(32), nullable=False)
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )

    note: Mapped["Note"] = relationship(back_populates="attachments")

    def __repr__(self) -> str:
        return (
            f"<Attachment id={self.id} note_id={self.note_id} "
            f"type={self.file_type!r} name={self.original_name!r}>"
        )

    def to_dict(self) -> dict:
        """Serialize the attachment for JSON API responses.

        Returns:
            dict: Plain-data representation of the attachment.
        """
        return {
            "id": self.id,
            "note_id": self.note_id,
            "file_path": self.file_path,
            "file_type": self.file_type,
            "original_name": self.original_name,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }
