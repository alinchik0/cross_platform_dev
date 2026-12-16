# 06. High-Level Design (HLD)

## 1. Introduction

This document outlines the high-level architecture and design of the Writer's Map application. It defines the system components, their interactions, the database schema, and the technology stack, providing a blueprint for the implementation phase.

## 2. System Architecture

Writer's Map follows a traditional Client-Server architecture, specifically a Model-View-Controller (MVC) pattern adapted for a modern web stack. The application is designed to run locally, with the Flask server acting as both the API provider and the static file server.

### 2.1 Architectural Components

1. **Presentation Layer (Frontend):**
   - Built with HTML5, CSS3 (Bootstrap 5), and vanilla JavaScript (ES6+).
   - Responsible for rendering the UI, handling user interactions, and managing client-side state.
   - Integrates a WYSIWYG editor (TinyMCE or Quill) for rich text editing.

2. **Application Layer (Backend):**
   - Built with Python and Flask.
   - Organized using Flask Blueprints to separate routes and logic by domain (e.g., `projects`, `notes`, `export`).
   - Handles business logic, request validation, and API routing.

3. **Data Access Layer (ORM):**
   - Utilizes SQLAlchemy as the Object-Relational Mapper (ORM).
   - Abstracts raw SQL queries and manages database sessions and transactions.

4. **Data Storage Layer:**
   - **Relational Data:** SQLite database (`writers_map.db`) stores structured metadata, text content, and relationships.
   - **File Storage:** Local file system (`/static/uploads/`) stores binary media attachments (images, audio, video).

5. **External Integrations:**
   - **LanguageTool API:** Accessed via HTTP POST requests from the backend (acting as a proxy) or directly from the frontend to check grammar and spelling.

## 3. Database Schema Design

The database is normalized to reduce redundancy while maintaining query performance. Below is the logical schema for the core entities.

### 3.1 Entity Relationship Overview

- **Project** (1) ---- (N) **Note**
- **Project** (1) ---- (N) **Category**
- **Note** (N) ---- (1) **Category**
- **Note** (N) ---- (N) **Tag** (via `note_tags` junction table)
- **Note** (1) ---- (N) **Attachment**
- **Note** (N) ---- (N) **Note** (via `note_links` junction table)

### 3.2 Table Definitions

**projects**
- `id` (Integer, Primary Key)
- `title` (String, Not Null)
- `description` (Text, Nullable)
- `created_at` (DateTime)
- `updated_at` (DateTime)

**categories**
- `id` (Integer, Primary Key)
- `project_id` (Integer, Foreign Key -> projects.id)
- `name` (String, Not Null)

**notes**
- `id` (Integer, Primary Key)
- `project_id` (Integer, Foreign Key -> projects.id)
- `category_id` (Integer, Foreign Key -> categories.id, Nullable)
- `title` (String, Not Null)
- `content` (Text / HTML, Nullable)
- `created_at` (DateTime)
- `updated_at` (DateTime)

**tags**
- `id` (Integer, Primary Key)
- `name` (String, Unique, Not Null)

**note_tags**
- `note_id` (Integer, Foreign Key -> notes.id)
- `tag_id` (Integer, Foreign Key -> tags.id)
- *Composite Primary Key: (note_id, tag_id)*

**attachments**
- `id` (Integer, Primary Key)
- `note_id` (Integer, Foreign Key -> notes.id)
- `file_path` (String, Not Null)
- `file_type` (String, e.g., 'image', 'audio', 'video')
- `original_name` (String)

**note_links**
- `source_note_id` (Integer, Foreign Key -> notes.id)
- `target_note_id` (Integer, Foreign Key -> notes.id)
- *Composite Primary Key: (source_note_id, target_note_id)*

## 4. API Interface Design

The backend exposes a RESTful JSON API. All endpoints require standard HTTP methods and return appropriate status codes (200 OK, 201 Created, 400 Bad Request, 404 Not Found, 500 Internal Server Error).

### 4.1 Core Endpoints

- `GET /api/projects` - Retrieve all projects.
- `POST /api/projects` - Create a new project.
- `GET /api/projects/<int:project_id>` - Retrieve project details and associated metadata.
- `PUT /api/projects/<int:project_id>` - Update project details.
- `DELETE /api/projects/<int:project_id>` - Delete project and cascade delete related data.

- `GET /api/projects/<int:project_id>/notes` - Retrieve notes for a specific project (supports query params for filtering by category/tag).
- `POST /api/projects/<int:project_id>/notes` - Create a new note.
- `PUT /api/notes/<int:note_id>` - Update note content (utilized by the auto-save feature).

- `POST /api/upload` - Handle multipart/form-data for media attachments. Returns the saved file path.

- `POST /api/export/<format>` - Trigger document generation. Accepts `project_id` or `note_id` and `format` (docx, pdf, txt). Returns the generated file stream.

## 5. Technology Stack and Dependencies

### 5.1 Backend Dependencies
- `Flask`: Micro web framework for routing and request handling.
- `Flask-SQLAlchemy`: ORM for database interactions.
- `Flask-Migrate`: Database schema migration tool (wrapper for Alembic).
- `python-docx`: Library for generating Microsoft Word documents.
- `WeasyPrint`: Library for rendering HTML/CSS to PDF.
- `requests`: HTTP library for proxying LanguageTool API calls.

### 5.2 Frontend Dependencies
- `Bootstrap 5`: CSS framework for responsive layout and UI components.
- `TinyMCE` (or `Quill.js`): WYSIWYG rich text editor.
- `Vanilla JS`: Custom scripts for UI state management, auto-save debouncing, and dynamic DOM manipulation.

## 6. Execution and Deployment Flow

1. **Initialization:** The user runs `python app.py`. Flask initializes the SQLAlchemy engine, applies pending migrations, and starts the local development server on `http://localhost:5000`.
2. **Request Lifecycle:** The browser sends an HTTP request. Flask routes it to the appropriate Blueprint. The controller validates the input, interacts with the model (database), and returns a JSON response or renders a Jinja2 template.
3. **Auto-save Cycle:** The frontend editor triggers a `debounce` function on keystrokes. After the configured interval (e.g., 120s), it sends a `PUT` request to `/api/notes/<id>` with the current HTML content.
4. **Export Cycle:** The user requests an export. The backend fetches the HTML content, passes it through the respective rendering engine (e.g., WeasyPrint for PDF), and streams the binary file back to the browser with appropriate `Content-Disposition` headers.