# 03. Business Requirements Document (BRD)

## 1. Introduction

### 1.1 Purpose
The purpose of this Business Requirements Document (BRD) is to define the high-level business objectives, scope, and stakeholder requirements for the "Writer's Map" application. It serves as the foundational agreement between the project owner and development team, ensuring alignment on the business value to be delivered.

### 1.2 Document Conventions
- **MVP:** Minimum Viable Product
- **CRUD:** Create, Read, Update, Delete
- **WYSIWYG:** What You See Is What You Get

## 2. Business Problem Statement

Authors and researchers currently rely on a fragmented ecosystem of tools to manage their workflow. They use mind-mapping software for plotting, standard word processors for drafting, and disparate file systems for storing reference materials. This fragmentation leads to:
1. **Context Switching Overhead:** Loss of productivity when moving between applications.
2. **Data Silos:** Inability to easily link structural metadata (e.g., character traits) with the actual manuscript text.
3. **Privacy and Cost Concerns:** Many integrated solutions require cloud subscriptions, posing risks to data sovereignty and incurring recurring costs.

## 3. Business Objectives

The primary business objective is to develop a unified, local-first writing environment that reduces workflow fragmentation. 

Specific objectives include:
- **Consolidation:** Reduce the number of external tools required for the writing process from an average of three to one.
- **Cost Reduction:** Provide a zero-cost alternative to premium software like Scrivener for the core writing workflow.
- **Data Privacy:** Ensure 100% of user data remains on the local machine by default, eliminating cloud dependency.

## 4. Project Scope

### 4.1 In-Scope
The MVP will deliver a fully functional local web application capable of:
- Managing multiple distinct writing projects.
- Creating and categorizing notes with custom metadata.
- Providing a distraction-free text editor with grammar assistance.
- Exporting finalized content to industry-standard formats (DOCX, PDF, TXT).

### 4.2 Out-of-Scope
The following features are explicitly excluded from the MVP to ensure timely delivery:
- Cloud synchronization and multi-user collaboration.
- Advanced visual graph rendering (node-link diagrams).
- Mobile application development.

## 5. Stakeholder Requirements

| Stakeholder | Requirement | Priority |
|-------------|-------------|----------|
| **End User (Writer)** | Must be able to create custom categories for notes without technical configuration. | High |
| **End User (Writer)** | Must have access to a reliable spell-check and grammar-check mechanism. | High |
| **End User (Writer)** | Must be able to export text without losing formatting. | High |
| **Product Owner** | The application must be deployable and runnable locally with a single command. | High |
| **Developer** | The technology stack must be lightweight and require no external paid APIs for core functionality. | Medium |

## 6. Business Rules

1. **Data Locality:** By default, all project data, including text and media attachments, must be stored in a local SQLite database and local file system. No data shall be transmitted to external servers without explicit user action (e.g., using the LanguageTool API).
2. **Project Isolation:** Notes and categories created in one project must not be visible or accessible in another project.
3. **Export Integrity:** Exported documents must retain basic text formatting (bold, italics, headers) applied within the editor.

## 7. Assumptions and Dependencies

### 7.1 Assumptions
- The end user has a modern web browser installed (Chrome, Firefox, Edge, Safari).
- The end user has Python 3.11 or higher installed on their local machine.
- The user has a stable internet connection if they choose to use the external LanguageTool API for advanced grammar checking (though a fallback local mechanism will be provided).

### 7.2 Dependencies
- **LanguageTool Public API:** Relies on the availability of the free tier of the LanguageTool API for grammar checking.
- **Open Source Libraries:** Relies on the continued maintenance and compatibility of Flask, SQLAlchemy, python-docx, and WeasyPrint.