# routes/projects.py
"""Project management API routes.

Implements CRUD operations for projects as defined in 04-FRD.md (FR-PM-01 to FR-PM-04)
and 06-HLD.md (Section 4.1 Core Endpoints).
"""

from flask import Blueprint, jsonify, request

from extensions import db
from models.project import Project
from services.validation import validate_project_data

projects_bp = Blueprint("projects", __name__, url_prefix="/api/projects")


@projects_bp.route("", methods=["GET"])
def get_projects():
    """Retrieve all projects."""
    projects = Project.query.order_by(Project.updated_at.desc()).all()
    return jsonify({"projects": [p.to_dict() for p in projects]}), 200


@projects_bp.route("", methods=["POST"])
def create_project():
    """Create a new project."""
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request payload must be valid JSON"}), 400

    is_valid, error_msg, sanitized = validate_project_data(data)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    new_project = Project(
        title=sanitized["title"],
        description=sanitized["description"]
    )
    
    db.session.add(new_project)
    db.session.commit()
    
    return jsonify({"project": new_project.to_dict(), "message": "Project created successfully"}), 201


@projects_bp.route("/<int:project_id>", methods=["GET"])
def get_project(project_id: int):
    """Retrieve project details by ID."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
        
    return jsonify({"project": project.to_dict()}), 200


@projects_bp.route("/<int:project_id>", methods=["PUT"])
def update_project(project_id: int):
    """Update project metadata."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request payload must be valid JSON"}), 400

    is_valid, error_msg, sanitized = validate_project_data(data)
    if not is_valid:
        return jsonify({"error": error_msg}), 400

    project.title = sanitized["title"]
    project.description = sanitized["description"]
    
    db.session.commit()
    
    return jsonify({"project": project.to_dict(), "message": "Project updated successfully"}), 200


@projects_bp.route("/<int:project_id>", methods=["DELETE"])
def delete_project(project_id: int):
    """Delete a project and cascade delete associated notes and categories."""
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404

    db.session.delete(project)
    db.session.commit()
    
    return jsonify({"message": "Project deleted successfully"}), 200