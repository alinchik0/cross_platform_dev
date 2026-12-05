"""Category model — user-defined taxonomy within a project."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from extensions import db


class Category(db.Model):
    """A named grouping inside a project (e.g. "Characters", "Locations").

    Deleting a category cascades from Project; notes referencing it are
    set to NULL rather than deleted (FR-NC-02: categories are removable
    while their notes survive as uncategorized).
    """

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(128), nullable=False)

    project: Mapped["Project"] = relationship(back_populates="categories")
    # Read-only listing view; Note.category owns the FK column writes.
    # viewonly implies passive deletes, so DB-level SET NULL applies.
    notes: Mapped[list["Note"]] = relationship(
        "Note",
        foreign_keys="Note.category_id",
        viewonly=True,
    )

    def __repr__(self) -> str:
        return f"<Category id={self.id} name={self.name!r} project_id={self.project_id}>"

    def to_dict(self) -> dict:
        """Serialize the category for JSON API responses.

        Returns:
            dict: Plain-data representation of the category.
        """
        return {
            "id": self.id,
            "project_id": self.project_id,
            "name": self.name,
        }
