# FILE: services/validation.py
"""Input validation and sanitization helpers for the Writer's Map API.

Provides reusable functions to validate request payloads and sanitize
user-provided data, addressing NFR-SEC-04 (Input Sanitization).
"""

import re
from typing import Any, Dict, Optional, Tuple

from markupsafe import escape


def validate_required(data: Dict[str, Any], field: str, field_name: str) -> Tuple[bool, Optional[str]]:
	"""Check if a required field is present and not empty."""
	if field not in data or not isinstance(data[field], str) or not str(data[field]).strip():
		return False, f"{field_name} is required and must be a non-empty string."
	return True, None


def validate_string_length(value: str, max_length: int, field_name: str) -> Tuple[bool, Optional[str]]:
	"""Check if a string exceeds the maximum allowed length."""
	if len(value) > max_length:
		return False, f"{field_name} must not exceed {max_length} characters."
	return True, None


def sanitize_text(value: str) -> str:
	"""Sanitize plain text input by escaping HTML entities."""
	return str(escape(value))


def sanitize_html(value: str) -> str:
	"""Sanitize HTML content by stripping dangerous tags and attributes.

	Note: For production, consider adding `bleach` to requirements.txt with an
	allowlist of safe tags (e.g., b, i, u, h1-h6, ul, ol, li, a). This basic
	implementation removes script/style tags and javascript: URLs to prevent
	common XSS vectors, addressing NFR-SEC-04.
	"""
	if not value:
		return value

	# Remove script and style blocks
	cleaned = re.sub(r'(?is)<(script|style).*?>.*?</\1>', '', value)
	cleaned = re.sub(r'(?is)<(script|style).*?/>', '', cleaned)
	# Remove javascript: URLs (case-insensitive, with optional whitespace)
	cleaned = re.sub(r'(?i)javascript\s*:', '', cleaned)
	return cleaned.strip()


def validate_project_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str], Dict[str, Any]]:
	"""Validate payload for creating or updating a project."""
	errors = []
	sanitized = {}

	is_valid, err = validate_required(data, "title", "Title")
	if not is_valid:
		errors.append(err)
	else:
		title = str(data["title"]).strip()
		is_valid_len, err_len = validate_string_length(title, 255, "Title")
		if not is_valid_len:
			errors.append(err_len)
		else:
			sanitized["title"] = sanitize_text(title)

	if "description" in data and data["description"] is not None:
		desc = str(data["description"]).strip()
		if len(desc) > 5000:
			errors.append("Description must not exceed 5000 characters.")
		else:
			sanitized["description"] = desc if desc else None
	else:
		sanitized["description"] = None

	if errors:
		return False, "; ".join(errors), {}

	return True, None, sanitized


def validate_note_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str], Dict[str, Any]]:
	"""Validate payload for creating or updating a note."""
	errors = []
	sanitized = {}

	is_valid, err = validate_required(data, "title", "Title")
	if not is_valid:
		errors.append(err)
	else:
		title = str(data["title"]).strip()
		is_valid_len, err_len = validate_string_length(title, 255, "Title")
		if not is_valid_len:
			errors.append(err_len)
		else:
			sanitized["title"] = sanitize_text(title)

	if "content" in data and data["content"] is not None:
		sanitized["content"] = sanitize_html(str(data["content"]))
	else:
		sanitized["content"] = None

	if "category_id" in data and data["category_id"] is not None:
		if not isinstance(data["category_id"], int) or data["category_id"] <= 0:
			errors.append("category_id must be a positive integer.")
		else:
			sanitized["category_id"] = data["category_id"]
	else:
		sanitized["category_id"] = None

	if "tags" in data:
		if not isinstance(data["tags"], list):
			errors.append("tags must be a list of strings.")
		else:
			sanitized["tags"] = [
				sanitize_text(str(tag).strip())
				for tag in data["tags"] if str(tag).strip()
			]

	if "linked_note_ids" in data:
		if not isinstance(data["linked_note_ids"], list):
			errors.append("linked_note_ids must be a list of integers.")
		else:
			sanitized["linked_note_ids"] = [
				int(nid) for nid in data["linked_note_ids"]
				if isinstance(nid, int) and nid > 0
			]

	if errors:
		return False, "; ".join(errors), {}

	return True, None, sanitized


def validate_note_update_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str], Dict[str, Any]]:
	"""Validate payload for updating a note (title is optional, but at least one field must be present)."""
	errors = []
	sanitized = {}

	allowed_fields = {"title", "content", "category_id", "tags", "linked_note_ids"}
	present_fields = {k for k in data.keys() if k in allowed_fields}

	if not present_fields:
		return False, "At least one of the following fields must be provided: title, content, category_id, tags, linked_note_ids", {}

	if "title" in data:
		if not isinstance(data["title"], str) or not str(data["title"]).strip():
			errors.append("Title must be a non-empty string if provided.")
		else:
			title = str(data["title"]).strip()
			is_valid_len, err_len = validate_string_length(title, 255, "Title")
			if not is_valid_len:
				errors.append(err_len)
			else:
				sanitized["title"] = sanitize_text(title)

	if "content" in data and data["content"] is not None:
		sanitized["content"] = sanitize_html(str(data["content"]))
	elif "content" in data:
		sanitized["content"] = None

	if "category_id" in data and data["category_id"] is not None:
		if not isinstance(data["category_id"], int) or data["category_id"] <= 0:
			errors.append("category_id must be a positive integer.")
		else:
			sanitized["category_id"] = data["category_id"]
	elif "category_id" in data:
		sanitized["category_id"] = None

	if "tags" in data:
		if not isinstance(data["tags"], list):
			errors.append("tags must be a list of strings.")
		else:
			sanitized["tags"] = [
				sanitize_text(str(tag).strip())
				for tag in data["tags"] if str(tag).strip()
			]

	if "linked_note_ids" in data:
		if not isinstance(data["linked_note_ids"], list):
			errors.append("linked_note_ids must be a list of integers.")
		else:
			sanitized["linked_note_ids"] = [
				int(nid) for nid in data["linked_note_ids"]
				if isinstance(nid, int) and nid > 0
			]

	if errors:
		return False, "; ".join(errors), {}

	return True, None, sanitized


def validate_category_data(data: Dict[str, Any]) -> Tuple[bool, Optional[str], Dict[str, Any]]:
	"""Validate payload for creating or updating a category."""
	errors = []
	sanitized = {}

	is_valid, err = validate_required(data, "name", "Name")
	if not is_valid:
		errors.append(err)
	else:
		name = str(data["name"]).strip()
		is_valid_len, err_len = validate_string_length(name, 128, "Name")
		if not is_valid_len:
			errors.append(err_len)
		else:
			sanitized["name"] = sanitize_text(name)

	if errors:
		return False, "; ".join(errors), {}

	return True, None, sanitized