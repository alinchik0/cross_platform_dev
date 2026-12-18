# FILE: tests/test_export.py
import pytest


def test_export_txt(client, sample_project, sample_note, auth_headers):
    response = client.post(
        "/api/export/txt",
        json={"project_id": sample_project.id},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.data) > 0
    assert sample_project.title.encode('utf-8') in response.data


def test_export_docx(client, sample_project, sample_note, auth_headers):
    response = client.post(
        "/api/export/docx",
        json={"project_id": sample_project.id},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.data) > 0


def test_export_pdf(client, sample_project, sample_note, auth_headers):
    response = client.post(
        "/api/export/pdf",
        json={"project_id": sample_project.id},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert len(response.data) > 0


def test_export_no_notes(client, auth_headers):
    response = client.post(
        "/api/export/txt",
        json={"project_id": 999},
        headers=auth_headers
    )
    assert response.status_code == 404
    assert "No notes found" in response.json["error"]


def test_export_single_note(client, sample_note, auth_headers):
    response = client.post(
        "/api/export/txt",
        json={"note_id": sample_note.id},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert sample_note.title.encode('utf-8') in response.data