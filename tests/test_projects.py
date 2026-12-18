# FILE: tests/test_projects.py
import pytest
from models.note import Note

def test_get_projects_empty(client, auth_headers):
    response = client.get("/api/projects", headers=auth_headers)
    assert response.status_code == 200
    assert response.json["projects"] == []

def test_create_project(client, auth_headers):
	response = client.post(
		"/api/projects",
		json={"title": "New Project", "description": "A new project"},
		headers=auth_headers
	)
	assert response.status_code == 201
	assert response.json["project"]["title"] == "New Project"
	assert "created successfully" in response.json["message"].lower()


def test_create_project_missing_title(client, auth_headers):
	response = client.post(
		"/api/projects",
		json={"description": "No title provided"},
		headers=auth_headers
	)
	assert response.status_code == 400
	assert "required" in response.json["error"].lower()


def test_get_project_by_id(client, sample_project, auth_headers):
	response = client.get(f"/api/projects/{sample_project.id}", headers=auth_headers)
	assert response.status_code == 200
	assert response.json["project"]["id"] == sample_project.id


def test_get_project_not_found(client, auth_headers):
	response = client.get("/api/projects/999", headers=auth_headers)
	assert response.status_code == 404


def test_update_project(client, sample_project, auth_headers):
	response = client.put(
		f"/api/projects/{sample_project.id}",
		json={"title": "Updated Title", "description": "Updated Desc"},
		headers=auth_headers
	)
	assert response.status_code == 200
	assert response.json["project"]["title"] == "Updated Title"
	assert response.json["project"]["description"] == "Updated Desc"


def test_delete_project(client, sample_project, auth_headers):
	response = client.delete(f"/api/projects/{sample_project.id}", headers=auth_headers)
	assert response.status_code == 200
	assert "deleted successfully" in response.json["message"].lower()


def test_delete_project_cascade(client, sample_project, sample_note, auth_headers):
	# Save the note ID before any session manipulation
	note_id = sample_note.id

	response = client.delete(f"/api/projects/{sample_project.id}", headers=auth_headers)
	assert response.status_code == 200

	# Clear identity map to avoid ObjectDeletedError
	from extensions import db
	db.session.expunge_all()

	# Now do a clean query using the saved ID
	deleted_note = db.session.get(Note, note_id)
	assert deleted_note is None

def test_get_projects_with_data(client, sample_project, auth_headers):
	response = client.get("/api/projects", headers=auth_headers)
	assert response.status_code == 200
	assert len(response.json["projects"]) >= 1
	assert response.json["projects"][0]["title"] == sample_project.title