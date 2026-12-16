# routes/upload.py
"""File upload API routes.

Handles secure media attachment uploads for notes, enforcing validation
and size limits as per FR-MA-01..04 and NFR-SEC-02.
"""

from flask import Blueprint, jsonify, request

from extensions import db
from models.note import Note
from models.attachment import Attachment
from services.file_handler import validate_and_save_file

upload_bp = Blueprint("upload", __name__, url_prefix="/api")


@upload_bp.route("/notes/<int:note_id>/upload", methods=["POST"])
def upload_attachment(note_id: int):
	"""Handle multipart/form-data file upload for a specific note."""
	note = Note.query.get(note_id)
	if not note:
		return jsonify({"error": "Note not found"}), 404

	if "file" not in request.files:
		return jsonify({"error": "No file part in the request"}), 400

	file = request.files["file"]

	is_valid, error_msg, metadata = validate_and_save_file(file, note_id)
	if not is_valid:
		return jsonify({"error": error_msg}), 400

	new_attachment = Attachment(
		note_id=note_id,
		file_path=metadata["file_path"],
		file_type=metadata["file_type"],
		original_name=metadata["original_name"]
	)

	db.session.add(new_attachment)
	db.session.commit()

	return jsonify({
		"attachment": new_attachment.to_dict(),
		"message": "File uploaded successfully"
	}), 201