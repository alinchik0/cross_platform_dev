# 04. Functional Requirements Document (FRD)

## 1. Introduction

### 1.1 Purpose
This document details the specific functional requirements for the Writer's Map application. It translates the business requirements defined in the BRD into actionable technical specifications for the development team.

### 1.2 Scope
This document covers all user-facing features and system behaviors included in the Minimum Viable Product (MVP).

## 2. User Roles

Given the local-first nature of the application, there is a single primary user role:
- **Author (User):** The individual who creates, manages, and exports writing projects and notes.

## 3. Functional Modules

### 3.1 Project Management Module
The system shall allow the user to manage distinct writing projects.
- **FR-PM-01:** The system shall allow the user to create a new project, requiring a title and an optional description.
- **FR-PM-02:** The system shall display a dashboard listing all existing projects with their last modified dates.
- **FR-PM-03:** The system shall allow the user to edit project metadata (title, description).
- **FR-PM-04:** The system shall allow the user to delete a project, prompting for confirmation and cascading the deletion to all associated notes and media.

### 3.2 Note and Category Management Module
The system shall provide a flexible taxonomy for organizing ideas.
- **FR-NC-01:** The system shall allow the user to create custom categories within a specific project (e.g., "Characters", "Locations", "Plot Points").
- **FR-NC-02:** The system shall allow the user to rename or delete custom categories.
- **FR-NC-03:** The system shall allow the user to create a note, assigning it to a specific project and an optional category.
- **FR-NC-04:** The system shall allow the user to add custom tags (comma-separated or pill-based) to any note.
- **FR-NC-05:** The system shall support linking notes to one another (e.g., Note A references Note B).

### 3.3 Text Editor Module
The system shall provide a robust environment for drafting text.
- **FR-TE-01:** The system shall integrate a WYSIWYG editor supporting basic formatting (bold, italic, underline, headers, lists).
- **FR-TE-02:** The system shall implement an auto-save mechanism that persists draft changes to the database at a configurable interval (default: 120 seconds).
- **FR-TE-03:** The system shall display an auto-save status indicator (e.g., "Saving...", "Saved", "Error").
- **FR-TE-04:** The system shall integrate with the LanguageTool API to check spelling and grammar, highlighting errors and providing correction suggestions.

### 3.4 Media Attachment Module
The system shall support multimedia enrichment of notes.
- **FR-MA-01:** The system shall allow the user to upload image files (JPG, PNG, GIF) and attach them to a note.
- **FR-MA-02:** The system shall allow the user to upload audio (MP3) and video (MP4) files and attach them to a note.
- **FR-MA-03:** The system shall display inline previews for images and standard HTML5 media players for audio and video within the note view.
- **FR-MA-04:** The system shall enforce a maximum file size limit (default: 50MB per file) to prevent database bloat.

### 3.5 Search and Filter Module
The system shall enable efficient retrieval of information.
- **FR-SF-01:** The system shall provide a global search bar that queries note titles and content (full-text search).
- **FR-SF-02:** The system shall allow filtering the note list by category, tag, or creation/modification date.

### 3.6 Export Module
The system shall allow the user to extract content for external use.
- **FR-EX-01:** The system shall allow the user to export a single note or an entire project.
- **FR-EX-02:** The system shall generate a `.docx` file preserving basic text formatting.
- **FR-EX-03:** The system shall generate a `.pdf` file with standard page layout and typography.
- **FR-EX-04:** The system shall generate a plain `.txt` file stripping all formatting.

## 4. Key User Stories

| ID | As a... | I want to... | So that... |
|----|---------|--------------|------------|
| US-01 | Author | Create a new project for my novel | I can keep my notes separate from my academic research. |
| US-02 | Author | Create a custom category called "Suspects" | I can quickly filter notes related to the mystery plot. |
| US-03 | Author | Have my text auto-save every 2 minutes | I never lose my work if the browser crashes. |
| US-04 | Author | Check my grammar using an integrated tool | I can catch typos without leaving the application. |
| US-05 | Author | Export my draft to DOCX | I can send it to my editor or beta readers. |

## 5. API Endpoint Overview (RESTful Design)

The backend will expose the following primary RESTful endpoints:

- **Projects:**
  - `GET /api/projects` - List all projects.
  - `POST /api/projects` - Create a new project.
  - `GET /api/projects/<id>` - Get project details.
  - `PUT /api/projects/<id>` - Update project.
  - `DELETE /api/projects/<id>` - Delete project.

- **Notes:**
  - `GET /api/projects/<id>/notes` - List notes for a project.
  - `POST /api/projects/<id>/notes` - Create a new note.
  - `GET /api/notes/<note_id>` - Get note details (including content).
  - `PUT /api/notes/<note_id>` - Update note (used by auto-save).
  - `DELETE /api/notes/<note_id>` - Delete note.

- **Categories:**
  - `GET /api/projects/<id>/categories` - List categories.
  - `POST /api/projects/<id>/categories` - Create category.
  - `PUT /api/categories/<cat_id>` - Update category.
  - `DELETE /api/categories/<cat_id>` - Delete category.

- **Export:**
  - `POST /api/export/docx` - Generate DOCX.
  - `POST /api/export/pdf` - Generate PDF.
  - `POST /api/export/txt` - Generate TXT.

## 6. Data Flow and State Management

1. **Client-Side State:** The frontend will maintain the current view state (active project, active note, filter parameters) in memory. Auto-save drafts will be temporarily held in a debounce function before triggering an API call.
2. **Server-Side State:** The Flask backend is stateless. It processes API requests, interacts with the SQLite database via SQLAlchemy, and returns JSON responses.
3. **File Storage:** Media files are saved to the local filesystem (`/static/uploads/`), and the relative file path is stored in the SQLite database.