# services/file_handler.py
"""Secure file upload handling for the Writer's Map application.

Validates MIME types and extensions, enforces size limits, and generates
unique filenames to prevent directory traversal and execution attacks (NFR-SEC-02).
"""

import os
import uuid
from typing import Dict, Optional, Tuple

from flask import current_app
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "mp3", "mp4"}
ALLOWED_MIME_TYPES = {
	"image/jpeg",
	"image/png",
	"image/gif",
	"audio/mpeg",
	"video/mp4",
}


def get_file_type(mime_type: str) -> str:
	"""Determine coarse file type for frontend rendering decisions."""
	if mime_type.startswith("image/"):
		return "image"
	elif mime_type.startswith("audio/"):
		return "audio"
	elif mime_type.startswith("video/"):
		return "video"
	return "unknown"


def validate_and_save_file(file, note_id: int) -> Tuple[bool, Optional[str], Optional[Dict]]:
	"""Validate and save an uploaded file.

	Args:
		file: The Werkzeug FileStorage object from request.files.
		note_id: The ID of the note this attachment belongs to.

	Returns:
		Tuple of (is_valid, error_message, metadata_dict).
	"""
	if not file or not file.filename:
		return False, "No file provided", None

	# 1. Validate extension
	filename = secure_filename(file.filename)
	if not filename:
		return False, "Invalid filename", None

	ext = filename.rsplit(".", 1)[1].lower() if "." in filename else ""
	if ext not in ALLOWED_EXTENSIONS:
		return False, f"File extension '{ext}' is not allowed.", None

	# 2. Validate MIME type (NFR-SEC-02: MIME type verification)
	mime_type = file.content_type
	if mime_type not in ALLOWED_MIME_TYPES:
		return False, f"MIME type '{mime_type}' is not allowed.", None

	# 3. Enforce size limit (NFR-SEC-02, FR-MA-04)
	file.seek(0, os.SEEK_END)
	file_size = file.tell()
	file.seek(0)  # Reset pointer

	max_size = current_app.config.get("MAX_CONTENT_LENGTH", 50 * 1024 * 1024)
	if file_size > max_size:
		return False, f"File size exceeds the maximum limit of {max_size / (1024 * 1024):.0f}MB.", None

	# 4. Generate unique filename and save
	unique_filename = f"{uuid.uuid4().hex}.{ext}"
	upload_folder = current_app.config.get("UPLOAD_FOLDER")

	os.makedirs(upload_folder, exist_ok=True)
	file_path = os.path.join(upload_folder, unique_filename)
	file.save(file_path)

	# Store relative to the static directory for proper URL serving
	relative_path = f"uploads/{unique_filename}"

	metadata = {
		"file_path": relative_path,
		"file_type": get_file_type(mime_type),
		"original_name": filename,
		"note_id": note_id
	}

	return True, None, metadata