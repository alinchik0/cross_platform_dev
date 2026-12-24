"""Note graph API routes for visual mapping."""

from flask import Blueprint, jsonify

from extensions import db
from models.note import Note
from models.project import Project

note_map_bp = Blueprint("note_map", __name__, url_prefix="/api")


@note_map_bp.route("/projects/<int:project_id>/note-graph", methods=["GET"])
def get_note_graph(project_id: int):
	"""Retrieve note graph data for visual mapping within a project."""
	project = Project.query.get(project_id)
	if not project:
		return jsonify({"error": "Project not found"}), 404

	notes = Note.query.filter_by(project_id=project_id).all()

	nodes = []
	for note in notes:
		nodes.append({
			"id": note.id,
			"title": note.title,
			"category": note.category.name if note.category else "Uncategorized",
			"category_color": note.category.color if note.category else "#e0e0e0"
		})

	links = []
	for note in notes:
		for linked_note in note.linked_notes:
			links.append({
				"source": note.id,
				"target": linked_note.id
			})

	return jsonify({"nodes": nodes, "links": links}), 200