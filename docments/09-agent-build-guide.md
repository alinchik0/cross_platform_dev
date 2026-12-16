# 09. Agent Build Guide

## 1. Introduction

This document serves as the execution manual for the AI coding agent and the lead developer. It defines the methodology for translating the architectural and functional requirements into production-ready code, alongside the technical instructions for building, running, and maintaining the Writer's Map application.

## 2. AI Agent Implementation Strategy

To ensure code quality and alignment with the High-Level Design (HLD), the AI agent must adhere to an iterative, module-based implementation strategy. 

### 2.1 Execution Phases
1. **Scaffolding:** Generate the project directory structure, initialize the Flask application, configure SQLAlchemy, and set up the virtual environment.
2. **Data Layer:** Implement SQLAlchemy models based on the schema defined in the HLD. Generate and apply initial database migrations.
3. **API Layer:** Implement Flask Blueprints and RESTful endpoints. Focus on request validation, error handling, and JSON serialization.
4. **Service Layer:** Implement business logic, including file upload handling, export generation (DOCX, PDF, TXT), and LanguageTool API integration.
5. **Presentation Layer:** Generate HTML templates, CSS stylesheets, and JavaScript modules. Integrate the WYSIWYG editor and implement the auto-save debounce logic.

### 2.2 Code Generation Rules
- **Strict Stack Adherence:** Use only the technologies specified in the HLD (Flask, SQLAlchemy, Bootstrap 5, Vanilla JS). Do not introduce unapproved frameworks.
- **Modularity:** Keep routes, models, and utilities in separate files. Avoid monolithic script files.
- **Security First:** All database queries must use the ORM. All file uploads must be validated by MIME type and extension. All user inputs must be sanitized.
- **Documentation:** Include concise, professional docstrings for all Python classes and functions. Explain the "why" for complex logic, not the "what".

## 3. Technical Build and Setup Instructions

### 3.1 Prerequisites
- Python 3.11 or higher
- pip (Python package installer)
- Git

### 3.2 Environment Setup

1. **Clone the repository and navigate to the root directory:**
   ```bash
   git clone <repository_url>
   cd writers-map
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### 3.3 Database Initialization

1. **Initialize the database and apply migrations:**
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

2. **Create the local upload directory:**
   ```bash
   mkdir static/uploads
   ```

### 3.4 Running the Application

Start the local development server:
```bash
python app.py
```
Access the application via the browser at `http://localhost:5000`.

## 4. Project Directory Structure

The AI agent must generate the code conforming to the following structure:

```text
writers-map/
├── app.py                  # Application entry point
├── config.py               # Configuration variables
├── extensions.py           # Flask extensions (db, migrate)
├── models/                 # SQLAlchemy models
│   ├── __init__.py
│   ├── project.py
│   ├── note.py
│   └── category.py
├── routes/                 # Flask Blueprints
│   ├── __init__.py
│   ├── projects.py
│   ├── notes.py
│   └── export.py
├── services/               # Business logic
│   ├── __init__.py
│   ├── file_handler.py
│   └── grammar_checker.py
├── static/                 # Frontend assets
│   ├── css/
│   ├── js/
│   └── uploads/
├── templates/              # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   └── editor.html
├── migrations/             # Alembic database migrations
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

## 5. Export and Dependency Management

### 5.1 Managing Dependencies
All dependencies must be strictly version-pinned to ensure reproducible builds. Use the following command to generate the requirements file after installing new packages:
```bash
pip freeze > requirements.txt
```

### 5.2 Handling External APIs (LanguageTool)
The application relies on the LanguageTool public API. If the API is unreachable, the frontend must gracefully degrade to the browser's native spellchecker. The backend proxy endpoint (`/api/grammar-check`) must implement a timeout of 5 seconds and return a standardized error response if the external service fails.

## 6. Troubleshooting

| Issue | Cause | Resolution |
|-------|-------|------------|
| `ModuleNotFoundError` | Missing or uninstalled dependencies. | Ensure the virtual environment is activated and run `pip install -r requirements.txt`. |
| `sqlite3.OperationalError` | Database file is locked or missing. | Delete the `instance/writers_map.db` file and re-run `flask db upgrade`. |
| `WeasyPrint` missing system dependencies | PDF generation fails on Linux/macOS. | Install system-level dependencies (e.g., `pango`, `cairo`) as per WeasyPrint documentation. |
| Auto-save failing silently | JavaScript debounce error or API 500 error. | Check the browser Developer Tools Console and Network tab for specific error payloads. |