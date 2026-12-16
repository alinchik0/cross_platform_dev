# 02. Project Passport

## 1. General Information

| Attribute | Details |
|-----------|---------|
| **Project Name** | Writer's Map |
| **Document Version** | 1.0 |
| **Creation Date** | December 5, 2026 |
| **Project Manager / Lead Developer** | Lina |
| **Project Status** | In Progress |

## 2. Project Description

Writer's Map is a local-first web application designed to solve the problem of fragmented workflows for authors and researchers. It consolidates idea management, relationship tracking, and manuscript drafting into a single, privacy-focused environment. The application is built using a lightweight Python backend and a responsive JavaScript frontend, requiring no external cloud infrastructure for core operations.

## 3. Project Objectives (SMART)

1. **Specific:** Develop a functional Minimum Viable Product (MVP) featuring project management, categorized note-taking, a WYSIWYG text editor with grammar checking, and multi-format export capabilities.
2. **Measurable:** Successfully implement and test 7 core functional modules within the allocated timeframe.
3. **Achievable:** Utilize established, lightweight technologies (Flask, SQLAlchemy, Bootstrap) to ensure rapid development and stability.
4. **Relevant:** Address the specific pain points of writers who require structured organization alongside distraction-free writing tools.
5. **Time-bound:** Complete the MVP development, testing, and documentation within a 7-day sprint.

## 4. Project Scope

### 4.1 In-Scope (MVP Deliverables)
- **Project Management:** Create, read, update, and delete (CRUD) distinct writing projects.
- **Note Management:** CRUD operations for notes with custom, user-defined categories and tags.
- **Text Editor:** Integration of a WYSIWYG editor with basic formatting and LanguageTool API integration for grammar/spelling checks.
- **Auto-save Mechanism:** Configurable interval-based auto-saving of draft content.
- **Media Attachments:** Support for uploading and linking images, audio (MP3), and video (MP4) to notes.
- **Search and Filter:** Full-text search and filtering by category, tag, or date.
- **Export Engine:** Generation of project or note exports in DOCX, PDF, and TXT formats.

### 4.2 Out-of-Scope (Deferred to Post-MVP)
- Visual relationship graph (Mind Map / Node-link diagram).
- Chronological timeline view for events.
- Pre-defined note templates (e.g., Character Sheet).
- Dark mode / Theming engine.
- Cloud synchronization and multi-user collaboration.

## 5. Stakeholders

| Role | Name / Entity | Responsibility / Interest |
|------|---------------|---------------------------|
| Product Owner | Lina | Defines requirements, prioritizes features, final acceptance. |
| Lead Developer | Lina | Architecture, implementation, testing, and documentation. |
| End Users | Writers, Students | Primary beneficiaries; provide feedback on usability and workflow. |
| Academic Instructor | [Instructor Name] | Evaluates project methodology, code quality, and documentation standards. |

## 6. High-Level Schedule

| Phase | Duration | Key Deliverables |
|-------|----------|------------------|
| **Phase 1: Planning & Design** | Days 1-2 | Project documentation, database schema, UI wireframes. |
| **Phase 2: Backend Development** | Days 3-4 | API endpoints, database models, export logic, LanguageTool integration. |
| **Phase 3: Frontend Development** | Days 5-6 | UI implementation, editor integration, auto-save logic, state management. |
| **Phase 4: Testing & Refinement** | Day 7 | Unit/integration testing, bug fixing, final documentation review. |

## 7. Budget and Resources

| Resource Category | Allocation | Notes |
|-------------------|------------|-------|
| **Development Tools** | $0 | VS Code, Git, Python, Node.js (all open-source). |
| **Infrastructure** | $0 | Localhost development; SQLite requires no external DB hosting. |
| **Third-Party APIs** | $0 | LanguageTool public API (within free tier limits for local dev). |
| **Total Estimated Cost** | **$0** | Bootstrapped project utilizing open-source ecosystem. |

## 8. Risk Management

| Risk Description | Probability | Impact | Mitigation Strategy |
|------------------|-------------|--------|---------------------|
| **Scope Creep** | High | High | Strict adherence to the defined MVP scope; defer non-critical features to a backlog. |
| **LanguageTool API Rate Limits** | Medium | Medium | Implement local caching for checked text; fallback to basic browser spellcheck if API fails. |
| **Data Loss during Auto-save** | Low | High | Implement transactional SQLite writes; maintain a local draft cache in the browser. |
| **PDF Export Formatting Issues** | Medium | Low | Use robust rendering engines (WeasyPrint) and provide HTML fallback previews before export. |

## 9. Success Criteria

The project will be considered successfully delivered upon meeting the following conditions:
1. All features listed in Section 4.1 are fully functional and accessible via the local web interface.
2. The application passes all defined test cases in the Test Plan (Document 08) with zero critical or high-severity defects.
3. The UI is responsive, intuitive, and adheres to the defined minimalist/pastel design guidelines.
4. Export functions generate valid, correctly formatted DOCX, PDF, and TXT files.
5. All 10 documentation artifacts are completed, professionally formatted, and technically accurate.