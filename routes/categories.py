# routes/categories.py
"""Category management API routes.

Implements CRUD operations for categories as defined in 04-FRD.md (FR-NC-01, FR-NC-02)
and 06-HLD.md (Section 4.1 Core Endpoints).
"""

import random
from flask import Blueprint, jsonify, request

from extensions import db
from models.category import Category, PASTEL_COLORS
from models.project import Project
from models.note import Note
from services.validation import validate_category_data

categories_bp = Blueprint("categories", __name__, url_prefix="/api")


@categories_bp.route("/projects/<int:project_id>/categories", methods=["GET"])
def get_categories(project_id: int):
	"""Retrieve all categories for a specific project."""
	project = Project.query.get(project_id)
	if not project:
		return jsonify({"error": "Project not found"}), 404

	categories = Category.query.filter_by(project_id=project_id).order_by(Category.name).all()

	categories_data = []
	for cat in categories:
		note_count = Note.query.filter_by(category_id=cat.id).count()
		categories_data.append({
			"id": cat.id,
			"project_id": cat.project_id,
			"name": cat.name,
			"color": cat.color,
			"note_count": note_count
		})

	return jsonify({"categories": categories_data}), 200


@categories_bp.route("/projects/<int:project_id>/categories", methods=["POST"])
def create_category(project_id: int):
	"""Create a new category within a project."""
	project = Project.query.get(project_id)
	if not project:
		return jsonify({"error": "Project not found"}), 404

	data = request.get_json()
	if data is None:
		return jsonify({"error": "Request payload must be valid JSON"}), 400

	is_valid, error_msg, sanitized = validate_category_data(data)
	if not is_valid:
		return jsonify({"error": error_msg}), 400

	existing = Category.query.filter_by(
		project_id=project_id,
		name=sanitized["name"]
	).first()
	if existing:
		return jsonify({"error": "A category with this name already exists in the project"}), 409

	new_category = Category(
		project_id=project_id,
		name=sanitized["name"],
		color=random.choice(PASTEL_COLORS)
	)

	db.session.add(new_category)
	db.session.commit()

	return jsonify({"category": new_category.to_dict(), "message": "Category created successfully"}), 201


@categories_bp.route("/categories/<int:category_id>", methods=["PUT"])
def update_category(category_id: int):
	"""Update category metadata."""
	category = Category.query.get(category_id)
	if not category:
		return jsonify({"error": "Category not found"}), 404

	data = request.get_json()
	if data is None:
		return jsonify({"error": "Request payload must be valid JSON"}), 400

	is_valid, error_msg, sanitized = validate_category_data(data)
	if not is_valid:
		return jsonify({"error": error_msg}), 400

	existing = Category.query.filter(
		Category.project_id == category.project_id,
		Category.name == sanitized["name"],
		Category.id != category_id
	).first()
	if existing:
		return jsonify({"error": "A category with this name already exists in the project"}), 409

	category.name = sanitized["name"]
	db.session.commit()

	return jsonify({"category": category.to_dict(), "message": "Category updated successfully"}), 200


@categories_bp.route("/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id: int):
	"""Delete a category. Notes referencing it will be set to NULL (uncategorized)."""
	category = Category.query.get(category_id)
	if not category:
		return jsonify({"error": "Category not found"}), 404

	db.session.delete(category)
	db.session.commit()

	return jsonify({"message": "Category deleted successfully. Associated notes are now uncategorized."}), 200