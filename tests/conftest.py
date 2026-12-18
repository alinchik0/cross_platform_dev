import sys
import os

# Явно добавляем корневую папку проекта в начало sys.path
# Это предотвращает конфликт с глобальной библиотекой 'app' в site-packages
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
    """Create Flask app with TestingConfig and push app context."""
    app = create_app("testing")
    with app.app_context():
        yield app

@pytest.fixture(scope="function")
def client(app):
    """Flask test client."""
    return app.test_client()

@pytest.fixture(scope="function")
def db_session(app):
    """Create all tables before test, drop after for clean isolation."""
    with app.app_context():
        db.create_all()
        yield db.session
        db.session.remove()
        db.drop_all()

@pytest.fixture(scope="function")
def sample_project(db_session):
    """Create a test project in DB."""
    project = Project(title="Test Project", description="A test project")
    db_session.add(project)
    db_session.commit()
    return project

@pytest.fixture(scope="function")
def sample_category(db_session, sample_project):
    """Create a test category in sample_project."""
    category = Category(project_id=sample_project.id, name="Test Category")
    db_session.add(category)
    db_session.commit()
    return category

@pytest.fixture(scope="function")
def sample_note(db_session, sample_project, sample_category):
    """Create a test note in sample_project with sample_category."""
    note = Note(
        project_id=sample_project.id,
        category_id=sample_category.id,
        title="Test Note",
        content="Test content"
    )
    db_session.add(note)
    db_session.commit()
    return note

@pytest.fixture(scope="function")
def sample_note_2(db_session, sample_project):
    """Create a second note for testing links."""
    note = Note(
        project_id=sample_project.id,
        category_id=None,
        title="Test Note 2",
        content="Test content 2"
    )
    db_session.add(note)
    db_session.commit()
    return note

@pytest.fixture(scope="function")
def auth_headers():
    """Return standard JSON auth headers."""
    return {"Content-Type": "application/json"}