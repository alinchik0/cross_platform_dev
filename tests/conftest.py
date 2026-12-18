# tests/conftest.py
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import pytest
from app import create_app
from extensions import db
from models.project import Project
from models.category import Category
from models.note import Note


@pytest.fixture(scope="function")
def app():
    """Create Flask app with TestingConfig (in-memory DB)."""
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture(scope="function")
def sample_project(app):
    """Create a test project in the in-memory DB."""
    project = Project(title="Test Project", description="A test project")
    db.session.add(project)
    db.session.commit()
    return project


@pytest.fixture(scope="function")
def sample_category(app, sample_project):
    """Create a test category in sample_project."""
    category = Category(project_id=sample_project.id, name="Test Category")
    db.session.add(category)
    db.session.commit()
    return category


@pytest.fixture(scope="function")
def sample_note(app, sample_project, sample_category):
    """Create a test note in sample_project with sample_category."""
    note = Note(
        project_id=sample_project.id,
        category_id=sample_category.id,
        title="Test Note",
        content="Test content"
    )
    db.session.add(note)
    db.session.commit()
    return note


@pytest.fixture(scope="function")
def sample_note_2(app, sample_project):
    """Create a second note for testing links."""
    note = Note(
        project_id=sample_project.id,
        category_id=None,
        title="Test Note 2",
        content="Test content 2"
    )
    db.session.add(note)
    db.session.commit()
    return note


@pytest.fixture(scope="function")
def auth_headers():
    """Return standard JSON auth headers."""
    return {"Content-Type": "application/json"}