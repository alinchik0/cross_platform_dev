"""Model registry.

Importing every model here guarantees Alembic autogenerate sees all
tables via ``db.metadata``, and lets callers do ``from models import Note``.
"""

from models.association import note_links, note_tags
from models.attachment import Attachment
from models.category import Category
from models.note import Note
from models.project import Project
from models.tag import Tag

__all__ = [
    "Attachment",
    "Category",
    "Note",
    "Project",
    "Tag",
    "note_tags",
    "note_links",
]
