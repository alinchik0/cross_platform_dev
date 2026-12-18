# FILE: tests/test_upload.py
import io
import pytest
from extensions import db

def test_upload_file_success(client, sample_note):
	data = {
		"file": (io.BytesIO(b"fake image data"), "test.jpg", "image/jpeg")
	}
	response = client.post(f"/api/notes/{sample_note.id}/upload", data=data)
	assert response.status_code == 201
	assert response.json["attachment"]["original_name"] == "test.jpg"
	assert response.json["attachment"]["file_type"] == "image"


def test_upload_file_no_file(client, sample_note, auth_headers):
	response = client.post(
		f"/api/notes/{sample_note.id}/upload",
		data={},
		headers=auth_headers
	)
	assert response.status_code == 400
	assert "No file part" in response.json["error"]


def test_upload_file_invalid_extension(client, sample_note):
	data = {
		"file": (io.BytesIO(b"fake exe data"), "test.exe", "application/x-msdownload")
	}
	response = client.post(f"/api/notes/{sample_note.id}/upload", data=data)
	assert response.status_code == 400
	assert "not allowed" in response.json["error"].lower()


def test_upload_file_note_not_found(client, auth_headers):
	data = {
		"file": (io.BytesIO(b"fake image data"), "test.jpg", "image/jpeg")
	}
	response = client.post("/api/notes/999/upload", data=data, headers=auth_headers)
	assert response.status_code == 404


def test_upload_creates_attachment_record(client, sample_note):
	data = {
		"file": (io.BytesIO(b"fake image data"), "test.png", "image/png")
	}
	response = client.post(f"/api/notes/{sample_note.id}/upload", data=data)
	assert response.status_code == 201

	from models.attachment import Attachment
	attachment = db.session.query(Attachment).filter_by(note_id=sample_note.id).first()
	assert attachment is not None
	assert attachment.original_name == "test.png"
	assert attachment.file_type == "image"