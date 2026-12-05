"""Association (junction) tables for many-to-many relationships.

Kept in a dedicated module so both ``note`` and ``tag`` model files can
import them without circular imports, per schema section 3.2 of 06-HLD.md.
"""

from sqlalchemy import Column, ForeignKey, Table

from extensions import db

# Composite primary key (note_id, tag_id) enforces one row per pair.
note_tags = Table(
    "note_tags",
    db.metadata,
    Column("note_id", ForeignKey("notes.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

# Directed self-referential link table; deleting either note removes the link.
note_links = Table(
    "note_links",
    db.metadata,
    Column(
        "source_note_id",
        ForeignKey("notes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "target_note_id",
        ForeignKey("notes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)
