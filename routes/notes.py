# routes/notes.py
"""Note management API routes.

Implements CRUD operations for notes, including filtering, search, and linking,
as defined in 04-FRD.md (FR-NC-03, FR-NC-04, FR-NC-05, FR-SF-01, FR-SF-02)
and 06-HLD.md (Section 4.1 Core Endpoints).
"""

from flask import Blueprint, jsonify, request

from extensions import db
from models.note import Note
from models.project import Project
from models.category import Category
from models.tag import Tag
from models.association import note_links
from services.validation import validate_note_data, validate_note_update_data

notes_bp = Blueprint("notes", __name__, url_prefix="/api")

@notes_bp.route("/projects/<int:project_id>/notes", methods=["GET"])
def get_notes(project_id: int):
    """Retrieve notes for a specific project with optional filtering."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    query = Note.query.filter_by(project_id=project_id)

    category_id = request.args.get("category_id", type=int)
    if category_id:
        query = query.filter_by(category_id=category_id)

    tag_name = request.args.get("tag")
    if tag_name:
        query = query.join(Note.tags).filter(Tag.name.ilike(f"%{tag_name}%"))

    search_query = request.args.get("search")
    if search_query:
        search_term = f"%{search_query}%"
        query = query.filter(
            (Note.title.ilike(search_term)) | (Note.content.ilike(search_term))
        )

    notes = query.order_by(Note.updated_at.desc()).all()

    notes_data = []
    for n in notes:
        note_dict = n.to_dict(include_content=False)
        # Explicitly ensure category metadata is present for the frontend
        note_dict["category_name"] = n.category.name if n.category else None
        note_dict["category_color"] = n.category.color if n.category else None
        notes_data.append(note_dict)

    return jsonify({"notes": notes_data}), 200

@notes_bp.route("/projects/<int:project_id>/notes", methods=["POST"])
def create_note(project_id: int):
    """Create a new note within a project."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request payload must be valid JSON"}), 400

    is_valid, error_msg, sanitized = validate_note_data(data)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    if sanitized.get("category_id"):
        category = Category.query.get(sanitized["category_id"])
        if not category or category.project_id != project_id:
            return jsonify({"error": "Invalid category_id for this project"}), 400

    new_note = Note(
        project_id=project_id,
        category_id=sanitized.get("category_id"),
        title=sanitized["title"],
        content=sanitized.get("content")
    )

    db.session.add(new_note)
    db.session.flush()

    if "tags" in sanitized and sanitized["tags"]:
        for tag_name in sanitized["tags"]:
            tag = Tag.query.filter_by(name=tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.session.add(tag)
            new_note.tags.append(tag)

    if "linked_note_ids" in sanitized and sanitized["linked_note_ids"]:
        for target_id in sanitized["linked_note_ids"]:
            target_note = Note.query.get(target_id)
            if target_note and target_note.project_id == project_id:
                stmt = note_links.insert().values(
                    source_note_id=new_note.id,
                    target_note_id=target_id
                )
                db.session.execute(stmt)

    db.session.commit()

    return jsonify({"note": new_note.to_dict(include_content=True), "message": "Note created successfully"}), 201

@notes_bp.route("/notes/<int:note_id>", methods=["GET"])
def get_note(note_id: int):
    """Retrieve note details by ID, including full content and attachments."""
    note = Note.query.get(note_id)
    if not note:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({"note": note.to_dict(include_content=True)}), 200

@notes_bp.route("/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id: int):
    """Update note content (utilized by the auto-save feature)."""
    note = Note.query.get(note_id)
    if not note:
        return jsonify({"error": "Note not found"}), 404

    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request payload must be valid JSON"}), 400

    is_valid, error_msg, sanitized = validate_note_update_data(data)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    if "category_id" in sanitized:
        if sanitized["category_id"] is not None:
            category = Category.query.get(sanitized["category_id"])
            if not category or category.project_id != note.project_id:
                return jsonify({"error": "Invalid category_id for this note's project"}), 400
        note.category_id = sanitized["category_id"]

    if "title" in sanitized:
        note.title = sanitized["title"]

    if "content" in sanitized:
        note.content = sanitized["content"]

    if "tags" in sanitized:
        note.tags.clear()
        for tag_name in sanitized["tags"]:
            tag = Tag.query.filter_by(name=tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.session.add(tag)
            note.tags.append(tag)

    if "linked_note_ids" in sanitized:
        db.session.execute(
            note_links.delete().where(note_links.c.source_note_id == note.id)
        )
        for target_id in sanitized["linked_note_ids"]:
            target_note = Note.query.get(target_id)
            if target_note and target_note.project_id == note.project_id:
                stmt = note_links.insert().values(
                    source_note_id=note.id,
                    target_note_id=target_id
                )
                db.session.execute(stmt)

    db.session.commit()

    return jsonify({"note": note.to_dict(include_content=True), "message": "Note updated successfully"}), 200

@notes_bp.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id: int):
    """Delete a note."""
    note = Note.query.get(note_id)
    if not note:
        return jsonify({"error": "Note not found"}), 404

    db.session.delete(note)
    db.session.commit()

    return jsonify({"message": "Note deleted successfully"}), 200