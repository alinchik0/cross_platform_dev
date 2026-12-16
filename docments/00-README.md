# Writer's Map - Project Documentation

## Overview

Writer's Map is a local web application designed for writers, screenwriters, and authors working on large-scale text projects. The application provides a unified workspace that combines structured idea storage, visual relationship mapping between notes, and a text editor with grammar checking capabilities.

## Project Objective

To create a comprehensive writing environment that enables users to:
- Collect and organize creative ideas systematically
- Track relationships between characters, locations, and plot lines
- Write and edit manuscript text with integrated grammar checking
- Export content to standard document formats

## Documentation Structure

| Document | Description |
|----------|-------------|
| 00-README | Project overview and quick start guide |
| 01-business-strategy | Market analysis and business model |
| 02-project-passport | Project charter and scope definition |
| 03-BRD | Business requirements specification |
| 04-FRD | Functional requirements specification |
| 05-NFR | Non-functional requirements |
| 06-HLD | High-level system architecture |
| 07-roadmap-gantt | Project timeline and milestones |
| 08-test-plan | Testing strategy and acceptance criteria |
| 09-agent-build-guide | Build and deployment instructions |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python app.py

# Access in browser
http://localhost:5000
```

## Technology Stack

**Backend:**
- Python 3.11+
- Flask 3.0
- SQLAlchemy 2.0
- SQLite

**Frontend:**
- HTML5, CSS3, JavaScript (ES6+)
- Bootstrap 5
- TinyMCE 6 (WYSIWYG editor)

**Integrations:**
- LanguageTool API (grammar checking)
- python-docx (DOCX export)
- WeasyPrint (PDF export)