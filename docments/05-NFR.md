# 05. Non-Functional Requirements (NFR)

## 1. Introduction

This document defines the non-functional requirements for the Writer's Map application. These requirements specify the quality attributes, constraints, and operational parameters of the system, ensuring it meets the expected standards for performance, security, and maintainability.

## 2. Performance Requirements

- **NFR-PER-01 (API Response Time):** The backend API shall return standard JSON responses for CRUD operations within 200ms under normal load (single user).
- **NFR-PER-02 (Auto-save Latency):** The auto-save mechanism shall trigger a background API request without blocking the UI. The debounce interval shall be configurable, with a default of 120 seconds.
- **NFR-PER-03 (Export Generation):** The system shall generate a standard TXT export in under 2 seconds and a formatted DOCX/PDF export in under 10 seconds for a document containing up to 50,000 words.
- **NFR-PER-04 (Media Loading):** Images and media attachments shall utilize lazy loading to ensure the initial page load time remains under 1.5 seconds, regardless of the number of attachments in a note.

## 3. Security Requirements

- **NFR-SEC-01 (Data Locality):** All application data, including the SQLite database and uploaded media files, shall be stored exclusively on the local file system. No data shall be transmitted to external servers unless explicitly triggered by the user (e.g., Grammar Check API).
- **NFR-SEC-02 (File Upload Validation):** The system shall validate all uploaded files on the server side. It must verify file extensions (MIME type sniffing) and restrict uploads to allowed formats (JPG, PNG, GIF, MP3, MP4) to prevent the execution of malicious scripts.
- **NFR-SEC-03 (API Protection):** The application shall implement basic rate limiting on the LanguageTool API proxy endpoint to prevent abuse and respect third-party free-tier quotas.
- **NFR-SEC-04 (Input Sanitization):** All user inputs, particularly note content and titles, shall be sanitized on both the client and server sides to prevent Cross-Site Scripting (XSS) and SQL Injection attacks.

## 4. Usability and UI/UX Requirements

- **NFR-USE-01 (Visual Design):** The user interface shall adhere to a minimalist, pastel color palette. The design must prioritize readability and minimize visual clutter to support a distraction-free writing environment.
- **NFR-USE-02 (Responsiveness):** The frontend layout shall be fully responsive, adapting seamlessly to desktop, tablet, and mobile screen sizes using a fluid grid system (e.g., Bootstrap 5).
- **NFR-USE-03 (Accessibility):** The application shall maintain a minimum color contrast ratio of 4.5:1 for all text elements and ensure all interactive elements are navigable via keyboard.
- **NFR-USE-04 (Feedback):** The system shall provide immediate visual feedback for all user actions, including success toasts for saved data, loading spinners for exports, and clear error messages for failed operations.

## 5. Reliability and Data Integrity

- **NFR-REL-01 (Transactional Integrity):** All database write operations (especially auto-saves and note linking) shall be executed within database transactions to ensure atomicity and prevent partial data corruption.
- **NFR-REL-02 (Graceful Degradation):** If the external LanguageTool API is unreachable, the editor shall seamlessly fall back to the browser's native spell-checking mechanism without interrupting the user's workflow.
- **NFR-REL-03 (Error Handling):** The backend shall implement global exception handling to log errors internally and return standardized, non-revealing HTTP error codes and messages to the client.

## 6. Maintainability and Scalability

- **NFR-MAIN-01 (Code Architecture):** The backend shall follow the Model-View-Controller (MVC) pattern using Flask Blueprints to ensure logical separation of concerns and modular code organization.
- **NFR-MAIN-02 (Database Migrations):** The database schema shall be managed using a migration tool (e.g., Flask-Migrate/Alembic) to allow for non-destructive schema updates in future iterations.
- **NFR-MAIN-03 (Documentation):** All Python functions and complex JavaScript modules shall include docstrings and inline comments explaining the "why" behind non-obvious logic.

## 7. Compatibility and Portability

- **NFR-COM-01 (Browser Support):** The frontend shall be fully functional and visually consistent on the latest stable versions of Chrome, Firefox, Safari, and Edge.
- **NFR-COM-02 (Runtime Environment):** The application shall be compatible with Python 3.11 and higher, and shall run natively on Windows, macOS, and Linux without requiring OS-specific code modifications.
- **NFR-COM-03 (Dependency Management):** All project dependencies shall be strictly version-pinned in a `requirements.txt` file to ensure reproducible builds across different development environments.