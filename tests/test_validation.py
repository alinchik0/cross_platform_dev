# FILE: tests/test_validation.py
import pytest
from services.validation import (
    validate_project_data,
    validate_note_data,
    validate_note_update_data,
    sanitize_html,
    validate_category_data,
)


def test_validate_project_data_valid():
    is_valid, error, data = validate_project_data({"title": "Valid Project", "description": "Desc"})
    assert is_valid
    assert error is None
    assert data["title"] == "Valid Project"


def test_validate_project_data_missing_title():
    is_valid, error, data = validate_project_data({"description": "No title"})
    assert not is_valid
    assert "required" in error.lower()


def test_validate_project_data_long_title():
    is_valid, error, data = validate_project_data({"title": "a" * 256})
    assert not is_valid
    assert "must not exceed 255 characters" in error


def test_validate_note_data_valid():
    is_valid, error, data = validate_note_data({
        "title": "Valid Note",
        "content": "<p>Content</p>",
        "category_id": 1,
        "tags": ["tag1"],
        "linked_note_ids": [2]
    })
    assert is_valid
    assert error is None
    assert data["title"] == "Valid Note"


def test_validate_note_data_missing_title():
    is_valid, error, data = validate_note_data({"content": "No title"})
    assert not is_valid
    assert "required" in error.lower()


def test_validate_note_update_data_partial():
    is_valid, error, data = validate_note_update_data({"content": "Only content"})
    assert is_valid
    assert error is None
    assert data["content"] == "Only content"


def test_validate_note_update_data_empty():
    is_valid, error, data = validate_note_update_data({})
    assert not is_valid
    assert "At least one of the following fields must be provided" in error


def test_sanitize_html_removes_script():
    html = "<script>alert('xss')</script><p>Safe</p>"
    result = sanitize_html(html)
    assert "<script>" not in result
    assert "Safe" in result


def test_sanitize_html_removes_javascript_url():
    html = '<a href="javascript:alert(1)">Click</a>'
    result = sanitize_html(html)
    assert "javascript:" not in result.lower()


def test_validate_category_data_valid():
    is_valid, error, data = validate_category_data({"name": "Valid Category"})
    assert is_valid
    assert error is None
    assert data["name"] == "Valid Category"


def test_validate_category_data_empty_name():
    is_valid, error, data = validate_category_data({"name": "   "})
    assert not is_valid
    assert "required" in error.lower()