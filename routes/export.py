# routes/export.py
"""Export API routes.

Implements document generation endpoints (TXT, DOCX, PDF) as defined in
04-FRD.md (FR-EX-01 to FR-EX-04) and 06-HLD.md (Section 4.1).
"""

from flask import Blueprint, jsonify, request, send_file

from services.export_service import (
    export_to_txt,
    export_to_docx,
    export_to_pdf,
    get_notes_for_export
)

export_bp = Blueprint("export", __name__, url_prefix="/api/export")


@export_bp.route("/txt", methods=["POST"])
def export_txt():
    """Generate and download a plain text export."""
    data = request.get_json() or {}
    note_id = data.get("note_id")
    project_id = data.get("project_id")
    
    if not note_id and not project_id:
        return jsonify({"error": "Either note_id or project_id is required"}), 400
        
    notes = get_notes_for_export(note_id=note_id, project_id=project_id)
    if not notes:
        return jsonify({"error": "No notes found for export"}), 404
        
    project_title = notes[0].project.title if notes else "Export"
    filepath = export_to_txt(notes, project_title)
    
    return send_file(
        filepath,
        as_attachment=True,
        download_name=f"{project_title.replace(' ', '_')}_export.txt",
        mimetype="text/plain"
    )


@export_bp.route("/docx", methods=["POST"])
def export_docx():
    """Generate and download a DOCX export."""
    data = request.get_json() or {}
    note_id = data.get("note_id")
    project_id = data.get("project_id")
    
    if not note_id and not project_id:
        return jsonify({"error": "Either note_id or project_id is required"}), 400
        
    notes = get_notes_for_export(note_id=note_id, project_id=project_id)
    if not notes:
        return jsonify({"error": "No notes found for export"}), 404
        
    project_title = notes[0].project.title if notes else "Export"
    filepath = export_to_docx(notes, project_title)
    
    return send_file(
        filepath,
        as_attachment=True,
        download_name=f"{project_title.replace(' ', '_')}_export.docx",
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@export_bp.route("/pdf", methods=["POST"])
def export_pdf():
    """Generate and download a PDF export."""
    data = request.get_json() or {}
    note_id = data.get("note_id")
    project_id = data.get("project_id")
    
    if not note_id and not project_id:
        return jsonify({"error": "Either note_id or project_id is required"}), 400
        
    notes = get_notes_for_export(note_id=note_id, project_id=project_id)
    if not notes:
        return jsonify({"error": "No notes found for export"}), 404
        
    project_title = notes[0].project.title if notes else "Export"
    filepath = export_to_pdf(notes, project_title)
    
    return send_file(
        filepath,
        as_attachment=True,
        download_name=f"{project_title.replace(' ', '_')}_export.pdf",
        mimetype="application/pdf"
    )