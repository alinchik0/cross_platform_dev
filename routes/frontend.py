# routes/frontend.py
from flask import Blueprint, render_template

frontend_bp = Blueprint('frontend', __name__)


@frontend_bp.route('/')
def dashboard():
    """Render the dashboard page."""
    return render_template('index.html')


@frontend_bp.route('/project/<int:project_id>')
def project_view(project_id):
    """Render the project view page."""
    return render_template('project.html', project_id=project_id)


@frontend_bp.route('/project/<int:project_id>/note/new')
def new_note_editor(project_id):
    """Render the editor for creating a new note."""
    return render_template('editor.html', project_id=project_id, note_id=None)


@frontend_bp.route('/project/<int:project_id>/note/<int:note_id>')
def edit_note_editor(project_id, note_id):
    """Render the editor for an existing note."""
    return render_template('editor.html', project_id=project_id, note_id=note_id)