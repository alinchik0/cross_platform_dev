# FILE: tests/test_categories.py
import pytest
from extensions import db
from models.note import Note

def test_get_categories_empty(client, sample_project, auth_headers):
	response = client.get(f"/api/projects/{sample_project.id}/categories", headers=auth_headers)
	assert response.status_code == 200
	assert response.json["categories"] == []


def test_create_category(client, sample_project, auth_headers):
	response = client.post(
		f"/api/projects/{sample_project.id}/categories",
		json={"name": "New Category"},
		headers=auth_headers
	)
	assert response.status_code == 201
	assert response.json["category"]["name"] == "New Category"


def test_create_duplicate_category(client, sample_project, sample_category, auth_headers):
	response = client.post(
		f"/api/projects/{sample_project.id}/categories",
		json={"name": sample_category.name},
		headers=auth_headers
	)
	assert response.status_code == 409
	assert "already exists" in response.json["error"]


def test_update_category(client, sample_category, auth_headers):
	response = client.put(
		f"/api/categories/{sample_category.id}",
		json={"name": "Updated Category"},
		headers=auth_headers
	)
	assert response.status_code == 200
	assert response.json["category"]["name"] == "Updated Category"


def test_delete_category(client, sample_category, auth_headers):
	response = client.delete(f"/api/categories/{sample_category.id}", headers=auth_headers)
	assert response.status_code == 200
	assert "deleted successfully" in response.json["message"].lower()


def test_delete_category_sets_notes_null(client, sample_category, sample_note, auth_headers):
	response = client.delete(f"/api/categories/{sample_category.id}", headers=auth_headers)
	assert response.status_code == 200

	updated_note = db.session.get(Note, sample_note.id)
	assert updated_note.category_id is None


def test_get_categories_with_notes(client, sample_project, sample_category, sample_note, auth_headers):
	response = client.get(f"/api/projects/{sample_project.id}/categories", headers=auth_headers)
	assert response.status_code == 200
	categories = response.json["categories"]
	assert len(categories) == 1
	assert categories[0]["name"] == sample_category.name

	# Verify in DB that the category has the note associated
	from models.category import Category
	cat = db.session.get(Category, sample_category.id)
	assert len(cat.notes) == 1
	assert cat.notes[0].id == sample_note.id