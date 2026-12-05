# 08. Test Plan

## 1. Introduction

This document outlines the testing strategy, scope, and specific test cases for the Writer's Map application. The objective is to ensure that the Minimum Viable Product (MVP) meets all functional and non-functional requirements defined in the preceding documentation, and is stable for release.

## 2. Test Strategy

Given the 7-day development cycle, the testing strategy focuses on high-impact areas to ensure core functionality and data integrity.

- **Unit Testing:** Automated tests for backend business logic, specifically database models, API request validation, and export generation utilities.
- **Integration Testing:** Verification of interactions between the Flask backend, SQLAlchemy ORM, and the SQLite database.
- **Functional Testing:** Manual end-to-end testing of all user stories and UI workflows.
- **Security Testing:** Basic validation of file uploads and input sanitization to prevent common web vulnerabilities.

## 3. Test Environment

All testing will be conducted in the local development environment.

- **Operating System:** Windows 10/11 (Primary), macOS/Linux (Compatibility check).
- **Runtime:** Python 3.11+.
- **Database:** SQLite (Local file).
- **Browsers:** Google Chrome (Latest), Mozilla Firefox (Latest).
- **Tools:** `pytest` (Backend unit tests), Browser Developer Tools (Frontend debugging and network inspection).

## 4. Functional Test Cases

### 4.1 Project Management

| ID | Test Scenario | Steps to Reproduce | Expected Result |
|----|---------------|--------------------|-----------------|
| TC-PM-01 | Create New Project | 1. Navigate to Dashboard.<br>2. Click "New Project".<br>3. Enter title and description.<br>4. Submit. | Project is created, added to the list, and user is redirected to the project view. |
| TC-PM-02 | Delete Project Cascade | 1. Create a project with 3 notes and 2 attachments.<br>2. Delete the project. | Project is removed. Associated notes and local attachment files are permanently deleted. |

### 4.2 Note and Category Management

| ID | Test Scenario | Steps to Reproduce | Expected Result |
|----|---------------|--------------------|-----------------|
| TC-NC-01 | Create Custom Category | 1. Inside a project, go to Settings/Categories.<br>2. Add category "Characters". | Category is saved and appears in the dropdown filter for notes. |
| TC-NC-02 | Link Notes | 1. Open Note A.<br>2. Use the "Link Note" feature to select Note B. | Note B appears in the "Linked Notes" section of Note A. Clicking it navigates to Note B. |

### 4.3 Text Editor and Auto-save

| ID | Test Scenario | Steps to Reproduce | Expected Result |
|----|---------------|--------------------|-----------------|
| TC-TE-01 | Auto-save Trigger | 1. Open a note and start typing.<br>2. Wait for the configured interval (120s). | UI shows "Saving...", then "Saved". Database record is updated without page reload. |
| TC-TE-02 | Grammar Check Integration | 1. Type a sentence with intentional grammar errors.<br>2. Trigger the grammar check tool. | Errors are highlighted. Clicking an error shows a dropdown with suggested corrections. |

### 4.4 Export Functionality

| ID | Test Scenario | Steps to Reproduce | Expected Result |
|----|---------------|--------------------|-----------------|
| TC-EX-01 | Export to DOCX | 1. Open a formatted note.<br>2. Click Export -> DOCX. | A `.docx` file is downloaded. Opening it in Word preserves bold, italic, and header formatting. |
| TC-EX-02 | Export to PDF | 1. Open a project.<br>2. Click Export -> PDF. | A `.pdf` file is downloaded. Text is properly paginated and styled according to the default template. |

## 5. Non-Functional and Security Test Cases

| ID | Category | Test Scenario | Expected Result |
|----|----------|---------------|-----------------|
| TC-NFR-01 | Security | Upload a file with a `.py` or `.exe` extension disguised as an image. | Server rejects the upload. Returns HTTP 400 Bad Request with an "Invalid file type" message. |
| TC-NFR-02 | Security | Input `<script>alert('XSS')</script>` into the Note Title field. | The script tag is sanitized. The title displays as plain text, and the script does not execute. |
| TC-NFR-03 | Performance | Generate a PDF export for a note containing 10,000 words. | The export process completes in under 10 seconds. The browser UI remains responsive or shows a loading state. |

## 6. Defect Management

Defects identified during testing will be logged and categorized by severity to prioritize fixes.

- **Critical:** Application crash, data loss, or complete blockage of a core workflow (e.g., unable to save notes). Must be fixed immediately.
- **High:** Major feature malfunction without a workaround (e.g., PDF export fails, grammar check returns 500 error). Must be fixed before release.
- **Medium:** Minor feature malfunction with a viable workaround (e.g., UI misalignment on specific screen sizes). Should be fixed if time permits.
- **Low:** Cosmetic issues, typos in UI text, or minor UX inconveniences. Deferred to post-MVP backlog.

## 7. Exit Criteria

The testing phase will be considered complete, and the MVP ready for release, when the following conditions are met:

1. 100% of Critical and High severity defects are resolved and verified.
2. At least 90% of Medium severity defects are resolved.
3. All functional test cases (Section 4) pass successfully.
4. The application runs without unhandled exceptions during a continuous 30-minute usage session.