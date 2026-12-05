# 07. Roadmap and Gantt Chart

## 1. Schedule Overview

The development of the Writer's Map MVP is structured as a single, intensive 7-day sprint. The schedule is designed to prioritize core backend functionality and database architecture in the first half, followed by frontend integration and UI implementation, concluding with comprehensive testing and documentation finalization.

**Project Start Date:** December 1, 2026
**Project End Date:** December 7, 2026
**Total Duration:** 7 Days

## 2. Gantt Chart

The following table illustrates the task distribution across the 7-day development cycle.

| Task / Phase | Day 1 (Dec 1) | Day 2 (Dec 2) | Day 3 (Dec 3) | Day 4 (Dec 4) | Day 5 (Dec 5) | Day 6 (Dec 6) | Day 7 (Dec 7) |
|--------------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Phase 1: Planning & Design** | | | | | | | |
| Requirements & Schema Design | [X] | [X] | | | | | |
| UI Wireframing & Tech Setup | | [X] | | | | | |
| **Phase 2: Backend Development** | | | | | | | |
| Database Models & Migrations | | | [X] | [X] | | | |
| API Endpoints (Projects/Notes) | | | | [X] | [X] | | |
| Export & LanguageTool Logic | | | | | [X] | | |
| **Phase 3: Frontend Development** | | | | | | | |
| Base Layout & Routing | | | | | | [X] | |
| Editor & Auto-save Integration | | | | | | [X] | [X] |
| Media Upload & Search UI | | | | | | | [X] |
| **Phase 4: Testing & Refinement** | | | | | | | |
| Unit & Integration Testing | | | | | | | [X] |
| Bug Fixing & Final Polish | | | | | | | [X] |

## 3. Phase Breakdown and Deliverables

### Phase 1: Planning and Design (Days 1-2)
**Objective:** Establish the architectural foundation and design guidelines.
*   **Day 1:** Finalize database schema, define API contracts, and complete all project documentation (BRD, FRD, NFR).
*   **Day 2:** Create low-fidelity UI wireframes, set up the Git repository, configure the Python virtual environment, and initialize the Flask application structure.
*   **Deliverables:** Completed documentation suite, finalized ERD (Entity Relationship Diagram), initialized codebase.

### Phase 2: Backend Development (Days 3-5)
**Objective:** Implement core business logic, data persistence, and external integrations.
*   **Day 3:** Define SQLAlchemy models, configure the database engine, and set up Flask-Migrate for schema management.
*   **Day 4:** Develop RESTful API endpoints for Projects, Notes, and Categories. Implement request validation and error handling.
*   **Day 5:** Implement file upload handling, export logic (DOCX, PDF, TXT), and the LanguageTool API proxy service.
*   **Deliverables:** Fully functional REST API, working database migrations, operational export and grammar-checking services.

### Phase 3: Frontend Development (Days 5-7)
**Objective:** Build the user interface, integrate the WYSIWYG editor, and connect frontend state to the backend API.
*   **Day 5 (Late) / Day 6:** Construct the base HTML templates using Bootstrap 5. Implement the WYSIWYG editor (TinyMCE/Quill) and develop the JavaScript debounce logic for the auto-save feature.
*   **Day 7 (Early):** Build the UI components for media attachment previews, note filtering, and the global search interface.
*   **Deliverables:** Responsive and functional web interface, integrated rich text editor, working auto-save mechanism.

### Phase 4: Testing and Refinement (Day 7)
**Objective:** Ensure system stability, fix defects, and prepare for final delivery.
*   **Day 7 (Late):** Execute the Test Plan (Document 08). Perform manual UI testing, fix identified bugs, optimize database queries if necessary, and verify export file integrity.
*   **Deliverables:** Stable MVP build, zero critical/high-severity bugs, final codebase ready for submission.

## 4. Key Milestones

| Milestone | Target Date | Description |
|-----------|-------------|-------------|
| **M1: Architecture Freeze** | Day 2 | Database schema and API endpoints are finalized. No further structural changes. |
| **M2: Backend Complete** | Day 5 | All API endpoints return correct JSON responses; database operations are fully functional. |
| **M3: Feature Complete** | Day 6 | All UI components are built and connected to the backend. Core user flows are operational. |
| **M4: MVP Release** | Day 7 | Application passes all test cases. Documentation is finalized. Project is submitted. |

## 5. Critical Path and Dependencies

The critical path for this project lies in the **Backend Development (Phase 2)**, specifically the Database Models and API Endpoints. 

*   **Dependency 1:** Frontend development (Phase 3) cannot begin in earnest until the API contracts and database models (Phase 2) are stable. 
*   **Dependency 2:** The Export and LanguageTool integrations depend on the core Note API being fully functional.
*   **Mitigation:** To prevent bottlenecks, the backend and frontend will use mock JSON data for initial UI development if the API is delayed, allowing parallel progress where possible.