# services/export_service.py
"""Export service for generating TXT, DOCX, and PDF documents.

Implements FR-EX-01 to FR-EX-04, utilizing python-docx and fpdf2
while adhering to NFR-PER-03 (export generation time limits).
"""

import os
import re
import uuid
from datetime import datetime
from typing import List, Optional

from flask import current_app
from docx import Document
from fpdf import FPDF

from models.note import Note
from models.project import Project
from models.category import Category


def strip_html_tags(html_content: str) -> str:
	"""Remove HTML tags to produce plain text."""
	if not html_content:
		return ""
	text = re.sub(r'(?i)<(br|p|div|tr)\s*/*>', '\n', html_content)
	text = re.sub(r'(?i)</(p|div|tr|h[1-6])>', '\n', text)
	text = re.sub(r'<[^>]+>', '', text)
	text = text.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
	text = re.sub(r'\n\s*\n', '\n\n', text)
	return text.strip()


def export_to_txt(notes: List[Note], project_title: str = "Export") -> str:
	"""Export notes to a plain text file."""
	export_folder = os.path.join(current_app.config["UPLOAD_FOLDER"], "exports")
	os.makedirs(export_folder, exist_ok=True)

	filename = f"export_{uuid.uuid4().hex}.txt"
	filepath = os.path.join(export_folder, filename)

	with open(filepath, "w", encoding="utf-8") as f:
		f.write(f"=== {project_title} ===\n")
		f.write(f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

		for note in notes:
			f.write(f"--- {note.title} ---\n")
			if note.category:
				f.write(f"Category: {note.category.name}\n")
			f.write(f"Tags: {', '.join([t.name for t in note.tags])}\n\n")
			f.write(strip_html_tags(note.content or "") + "\n\n")

	return filepath


def export_to_docx(notes: List[Note], project_title: str = "Export") -> str:
	"""Export notes to a DOCX file, preserving basic formatting."""
	export_folder = os.path.join(current_app.config["UPLOAD_FOLDER"], "exports")
	os.makedirs(export_folder, exist_ok=True)

	filename = f"export_{uuid.uuid4().hex}.docx"
	filepath = os.path.join(export_folder, filename)

	doc = Document()
	doc.add_heading(project_title, 0)
	doc.add_paragraph(f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
	doc.add_page_break()

	for note in notes:
		doc.add_heading(note.title, level=1)

		meta_parts = []
		if note.category:
			meta_parts.append(f"Category: {note.category.name}")
		if note.tags:
			meta_parts.append(f"Tags: {', '.join([t.name for t in note.tags])}")
		if meta_parts:
			doc.add_paragraph(" | ".join(meta_parts), style="Intense Quote")

		content = note.content or ""
		paragraphs = re.split(r'\n|<br\s*/?>|</p>', content)

		for p_text in paragraphs:
			clean_text = strip_html_tags(p_text).strip()
			if not clean_text:
				continue

			if clean_text.startswith('# '):
				doc.add_heading(clean_text[2:], level=2)
			elif clean_text.startswith('## '):
				doc.add_heading(clean_text[3:], level=3)
			else:
				para = doc.add_paragraph()
				parts = re.split(r'(\*\*.*?\*\*|\*.*?\*)', clean_text)
				for part in parts:
					if not part:
						continue
					if part.startswith('**') and part.endswith('**'):
						para.add_run(part[2:-2]).bold = True
					elif part.startswith('*') and part.endswith('*'):
						para.add_run(part[1:-1]).italic = True
					else:
						para.add_run(part)

		doc.add_page_break()

	doc.save(filepath)
	return filepath


def export_to_pdf(notes: List[Note], project_title: str = "Export") -> str:
	"""Export notes to a PDF file using fpdf2 (pure Python, no system dependencies)."""
	export_folder = os.path.join(current_app.config["UPLOAD_FOLDER"], "exports")
	os.makedirs(export_folder, exist_ok=True)

	filename = f"export_{uuid.uuid4().hex}.pdf"
	filepath = os.path.join(export_folder, filename)

	pdf = FPDF()
	pdf.add_page()

	# Title
	pdf.set_font("Helvetica", "B", 16)
	pdf.cell(0, 10, project_title, align="C")
	pdf.ln(10)

	# Date
	pdf.set_font("Helvetica", "", 10)
	pdf.cell(0, 10, f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", align="C")
	pdf.ln(15)

	for i, note in enumerate(notes):
		if i > 0:
			pdf.add_page()

		# Note Title
		pdf.set_font("Helvetica", "B", 14)
		pdf.cell(0, 10, note.title)
		pdf.ln(8)

		# Metadata
		pdf.set_font("Helvetica", "I", 10)
		meta_parts = []
		if note.category:
			meta_parts.append(f"Category: {note.category.name}")
		if note.tags:
			meta_parts.append(f"Tags: {', '.join([t.name for t in note.tags])}")
		if meta_parts:
			pdf.cell(0, 8, " | ".join(meta_parts))
			pdf.ln(8)

		# Content
		pdf.set_font("Helvetica", "", 11)
		content = note.content or "<em>No content</em>"
		clean_content = strip_html_tags(content)
		if not clean_content:
			clean_content = "No content"

		pdf.multi_cell(0, 6, clean_content)
		pdf.ln(5)

	pdf.output(filepath)
	return filepath


def get_notes_for_export(note_id: Optional[int] = None, project_id: Optional[int] = None) -> List[Note]:
	"""Fetch notes based on provided note_id or project_id."""
	if note_id:
		note = Note.query.get(note_id)
		return [note] if note else []
	elif project_id:
		return Note.query.filter_by(project_id=project_id).order_by(Note.created_at.asc()).all()
	return []