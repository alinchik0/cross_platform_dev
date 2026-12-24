   // static/js/main.js
/**
 * Writer's Map - Frontend Application
 * Vanilla JavaScript ES6+
 */

// ============================================
// API Helper Functions
// ============================================

const API_BASE = '/api';

async function apiCall(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const config = {
        headers: {
            'Content-Type': 'application/json',
        },
        ...options,
    };

    try {
        const response = await fetch(url, config);

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
        }

        const contentType = response.headers.get('content-type');
        if (contentType && contentType.includes('application/json')) {
            return await response.json();
        }

        return response;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ============================================
// Toast Notification System
// ============================================

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 300);
    }, 3000);
}

// ============================================
// Utility Functions
// ============================================

function getRandomPastelClass() {
    const classes = ['pastel-mint', 'pastel-lavender', 'pastel-peach', 'pastel-yellow', 'pastel-pink'];
    return classes[Math.floor(Math.random() * classes.length)];
}

function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function stripHtml(html) {
    const tmp = document.createElement('div');
    tmp.innerHTML = html;
    return tmp.textContent || tmp.innerText || '';
}

function truncateText(text, maxLength) {
    if (!text) return '';
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================================
// Dashboard Page Logic
// ============================================

let dashboardInitialized = false;

function initDashboard() {
    if (dashboardInitialized) return;
    dashboardInitialized = true;
    loadProjects();
    setupModalListeners();
}

async function loadProjects() {
    const grid = document.getElementById('projects-grid');
    const emptyState = document.getElementById('empty-state');
    if (!grid) return;

    try {
        const response = await apiCall('/projects');
        const projects = response.projects || response;

        if (!projects || projects.length === 0) {
            grid.innerHTML = '';
            if (emptyState) emptyState.style.display = 'block';
            return;
        }

        if (emptyState) emptyState.style.display = 'none';
        grid.innerHTML = projects.map(project => createProjectCard(project)).join('');

        grid.querySelectorAll('.project-card').forEach(card => {
            card.addEventListener('click', (e) => {
                if (!e.target.classList.contains('delete-btn')) {
                    window.location.href = `/project/${card.dataset.projectId}`;
                }
            });
        });

        grid.querySelectorAll('.delete-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                e.stopPropagation();
                const projectId = btn.closest('.project-card').dataset.projectId;
                await deleteProject(projectId);
            });
        });
    } catch (error) {
        showToast('Failed to load projects', 'error');
        console.error(error);
    }
}

function createProjectCard(project) {
    const pastelClass = getRandomPastelClass();
    const noteCount = project.note_count || 0;
    const lastUpdated = formatDate(project.updated_at || project.created_at);

    return `
        <div class="project-card ${pastelClass}" data-project-id="${project.id}">
            <button class="delete-btn" title="Delete project">&times;</button>
            <h3>${escapeHtml(project.title)}</h3>
            <p>${escapeHtml(truncateText(project.description || '', 100))}</p>
            <div class="project-meta">
                <span>${noteCount} notes</span>
                <span>${lastUpdated}</span>
            </div>
        </div>
    `;
}

async function deleteProject(projectId) {
    if (!confirm('Are you sure you want to delete this project? This action cannot be undone.')) return;
    try {
        await apiCall(`/projects/${projectId}`, { method: 'DELETE' });
        showToast('Project deleted successfully', 'success');
        loadProjects();
    } catch (error) {
        showToast('Failed to delete project', 'error');
        console.error(error);
    }
}

function setupModalListeners() {
    const modal = document.getElementById('new-project-modal');
    const newProjectBtn = document.getElementById('new-project-btn');
    const closeModalBtn = document.getElementById('close-modal-btn');
    const cancelModalBtn = document.getElementById('cancel-modal-btn');
    const form = document.getElementById('new-project-form');

    if (!modal || !newProjectBtn) return;

    newProjectBtn.addEventListener('click', () => { modal.style.display = 'flex'; });

    const closeModal = () => {
        modal.style.display = 'none';
        if (form) form.reset();
    };

    if (closeModalBtn) closeModalBtn.addEventListener('click', closeModal);
    if (cancelModalBtn) cancelModalBtn.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });

    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const title = document.getElementById('project-title').value.trim();
            const description = document.getElementById('project-description').value.trim();

            if (!title) {
                showToast('Title is required', 'error');
                return;
            }

            try {
                await apiCall('/projects', {
                    method: 'POST',
                    body: JSON.stringify({ title, description }),
                });
                showToast('Project created successfully', 'success');
                closeModal();
                loadProjects();
            } catch (error) {
                showToast('Failed to create project', 'error');
                console.error(error);
            }
        });
    }
}

// ============================================
// Project Page Logic
// ============================================

let projectPageInitialized = false;
let currentProjectId = null;
let activeCategoryId = null;

function initProjectPage() {
    if (projectPageInitialized) return;
    projectPageInitialized = true;

    const projectPage = document.querySelector('.project-page');
    if (!projectPage) return;

    currentProjectId = parseInt(projectPage.dataset.projectId);
    loadProjectDetails();
    loadCategories();
    loadNotes();
    setupProjectPageListeners();
}

async function loadProjectDetails() {
    if (!currentProjectId) return;
    try {
        const response = await apiCall(`/projects/${currentProjectId}`);
        const project = response.project || response;
        const titleDisplay = document.getElementById('project-title-display');
        const descDisplay = document.getElementById('project-description-display');
        if (titleDisplay) titleDisplay.textContent = project.title;
        if (descDisplay) descDisplay.textContent = project.description || '';
    } catch (error) {
        showToast('Failed to load project details', 'error');
        console.error(error);
    }
}

async function loadCategories() {
    if (!currentProjectId) return;
    const list = document.getElementById('categories-list');
    if (!list) return;

    try {
        const response = await apiCall(`/projects/${currentProjectId}/categories`);
        const categories = response.categories || response;

        list.innerHTML = categories.map(cat => `
            <li class="category-item ${activeCategoryId === cat.id ? 'active' : ''}" data-category-id="${cat.id}">
                <span>${escapeHtml(cat.name)}</span>
                <span class="category-count">${cat.note_count || 0}</span>
            </li>
        `).join('');

        list.querySelectorAll('.category-item').forEach(item => {
            item.addEventListener('click', () => {
                const categoryId = parseInt(item.dataset.categoryId);
                activeCategoryId = (activeCategoryId === categoryId) ? null : categoryId;
                loadCategories();
                loadNotes();
            });
        });
    } catch (error) {
        showToast('Failed to load categories', 'error');
        console.error(error);
    }
}

async function addCategory(name) {
    if (!currentProjectId || !name.trim()) return;
    try {
        await apiCall(`/projects/${currentProjectId}/categories`, {
            method: 'POST',
            body: JSON.stringify({ name: name.trim() }),
        });
        showToast('Category added', 'success');
        loadCategories();
    } catch (error) {
        showToast('Failed to add category', 'error');
        console.error(error);
    }
}

async function deleteCategory(categoryId) {
    if (!confirm('Delete this category? Notes will become uncategorized.')) return;
    try {
        await apiCall(`/categories/${categoryId}`, { method: 'DELETE' });
        showToast('Category deleted', 'success');
        if (activeCategoryId === categoryId) activeCategoryId = null;
        loadCategories();
        loadNotes();
    } catch (error) {
        showToast('Failed to delete category', 'error');
        console.error(error);
    }
}

async function loadNotes() {
    if (!currentProjectId) return;
    const grid = document.getElementById('notes-grid');
    const noNotesMsg = document.getElementById('no-notes-message');
    if (!grid) return;

    const searchInput = document.getElementById('search-input');
    const tagFilterInput = document.getElementById('tag-filter-input');
    const sortSelect = document.getElementById('sort-select');

    let endpoint = `/projects/${currentProjectId}/notes?`;
    if (activeCategoryId) endpoint += `category_id=${activeCategoryId}&`;
    if (searchInput && searchInput.value.trim()) endpoint += `search=${encodeURIComponent(searchInput.value.trim())}&`;
    if (tagFilterInput && tagFilterInput.value.trim()) endpoint += `tag=${encodeURIComponent(tagFilterInput.value.trim())}&`;
    if (sortSelect && sortSelect.value) endpoint += `sort=${sortSelect.value}`;

    try {
        const response = await apiCall(endpoint);
        const notes = response.notes || response;

        if (!notes || notes.length === 0) {
            grid.innerHTML = '';
            if (noNotesMsg) noNotesMsg.style.display = 'block';
            return;
        }

        if (noNotesMsg) noNotesMsg.style.display = 'none';
        grid.innerHTML = notes.map(note => createNoteCard(note)).join('');

        grid.querySelectorAll('.note-card').forEach(card => {
            card.addEventListener('click', (e) => {
                if (!e.target.classList.contains('note-delete-btn')) {
                    window.location.href = `/project/${currentProjectId}/note/${card.dataset.noteId}`;
                }
            });
        });

        grid.querySelectorAll('.note-delete-btn').forEach(btn => {
            btn.addEventListener('click', async (e) => {
                e.stopPropagation();
                await deleteNote(btn.closest('.note-card').dataset.noteId);
            });
        });
    } catch (error) {
        showToast('Failed to load notes', 'error');
        console.error(error);
    }
}

function createNoteCard(note) {
    let pastelClass = getRandomPastelClass();
    if (note.category_color) {
        const colorMap = {
            '#b5ead7': 'pastel-mint',
            '#c7ceea': 'pastel-lavender',
            '#ffdac1': 'pastel-peach',
            '#fdfd96': 'pastel-yellow',
            '#ffb7b2': 'pastel-pink'
        };
        pastelClass = colorMap[note.category_color] || getRandomPastelClass();
    }

    const preview = truncateText(stripHtml(note.content || ''), 100);
    const date = formatDate(note.created_at);

    let tagsHtml = '';
    if (note.tags && note.tags.length > 0) {
        tagsHtml = `<div class="tags-container">${note.tags.map(tag => `<span class="tag-pill">${escapeHtml(tag)}</span>`).join('')}</div>`;
    }

    let categoryBadge = '';
    if (note.category_name) {
        categoryBadge = `<span class="category-badge">${escapeHtml(note.category_name)}</span>`;
    }

    return `
        <div class="note-card ${pastelClass}" data-note-id="${note.id}">
            <button class="note-delete-btn" title="Delete note">&times;</button>
            <h4>${escapeHtml(note.title || 'Untitled')}</h4>
            ${categoryBadge}
            ${tagsHtml}
            <div class="note-preview">${preview}</div>
            <div class="note-meta"><span>${date}</span></div>
        </div>
    `;
}

async function deleteNote(noteId) {
    if (!confirm('Delete this note?')) return;
    try {
        await apiCall(`/notes/${noteId}`, { method: 'DELETE' });
        showToast('Note deleted', 'success');
        loadNotes();
    } catch (error) {
        showToast('Failed to delete note', 'error');
        console.error(error);
    }
}

function setupProjectPageListeners() {
    const addCatBtn = document.getElementById('add-category-btn');
    const newCatInput = document.getElementById('new-category-input');
    if (addCatBtn && newCatInput) {
        addCatBtn.addEventListener('click', () => { addCategory(newCatInput.value); newCatInput.value = ''; });
        newCatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') { addCategory(newCatInput.value); newCatInput.value = ''; }
        });
    }

    const searchInput = document.getElementById('search-input');
    if (searchInput) searchInput.addEventListener('input', debounce(loadNotes, 300));

    const tagFilterInput = document.getElementById('tag-filter-input');
    if (tagFilterInput) tagFilterInput.addEventListener('input', debounce(loadNotes, 300));

    const sortSelect = document.getElementById('sort-select');
    if (sortSelect) sortSelect.addEventListener('change', loadNotes);

    const clearFiltersBtn = document.getElementById('clear-filters-btn');
    if (clearFiltersBtn) {
        clearFiltersBtn.addEventListener('click', () => {
            if (searchInput) searchInput.value = '';
            if (tagFilterInput) tagFilterInput.value = '';
            if (sortSelect) sortSelect.value = 'date_desc';
            activeCategoryId = null;
            loadCategories();
            loadNotes();
        });
    }
}

// ============================================
// Editor Page Logic
// ============================================

let editorInitialized = false;
let quillInstance = null;
let autoSaveInterval = null;
let hasUnsavedChanges = false;
let currentNoteId = null;
let currentEditorProjectId = null;
let isNewNote = false;
let originalNoteData = {};

function initEditor() {
    if (editorInitialized) return;
    editorInitialized = true;

    const editorPage = document.querySelector('.editor-page');
    if (!editorPage) return;

    currentEditorProjectId = parseInt(editorPage.dataset.projectId);
    const noteIdAttr = editorPage.dataset.noteId;
    isNewNote = editorPage.dataset.isNew === 'true';

    if (noteIdAttr && !isNewNote) {
        currentNoteId = parseInt(noteIdAttr);
    }

    loadCategoriesForEditor();
    loadAllNotesForLinking();

    if (currentNoteId && !isNewNote) {
        loadNote(currentNoteId);
    }

    initializeQuill();
    setupEditorListeners();
    startAutoSave();
}

async function loadCategoriesForEditor() {
    if (!currentEditorProjectId) return;
    const select = document.getElementById('category-select');
    if (!select) return;

    try {
        const response = await apiCall(`/projects/${currentEditorProjectId}/categories`);
        const categories = response.categories || response;
        select.innerHTML = '<option value="">Uncategorized</option>' +
            categories.map(cat => `<option value="${cat.id}">${escapeHtml(cat.name)}</option>`).join('');
    } catch (error) {
        console.error('Failed to load categories for editor:', error);
    }
}

async function loadAllNotesForLinking() {
    if (!currentEditorProjectId) return;
    const select = document.getElementById('link-note-select');
    if (!select) return;

    try {
        const response = await apiCall(`/projects/${currentEditorProjectId}/notes`);
        const notes = response.notes || response;
        const filteredNotes = notes.filter(n => n.id !== currentNoteId);

        select.innerHTML = '<option value="">Select note to link...</option>' +
            filteredNotes.map(note => `<option value="${note.id}">${escapeHtml(note.title || 'Untitled')}</option>`).join('');
    } catch (error) {
        console.error('Failed to load notes for linking:', error);
    }
}

async function loadNote(noteId) {
    try {
        const response = await apiCall(`/notes/${noteId}`);
        const note = response.note || response;
        originalNoteData = {
            title: note.title,
            content: note.content,
            category_id: note.category_id,
            tags: note.tags || [],
            linked_note_ids: note.linked_note_ids || []
        };

        const titleInput = document.getElementById('note-title');
        if (titleInput) titleInput.value = note.title || '';

        if (quillInstance) {
            quillInstance.root.innerHTML = note.content || '';
        }

        const categorySelect = document.getElementById('category-select');
        if (categorySelect && note.category_id) {
            categorySelect.value = note.category_id;
        }

        renderTags(note.tags || []);
        renderLinkedNotes(note.linked_notes || []);
        renderAttachments(note.attachments || []);
        setAutosaveStatus('saved');
    } catch (error) {
        showToast('Failed to load note', 'error');
        console.error(error);
    }
}

function initializeQuill() {
    const editorContainer = document.getElementById('note-editor');
    if (!editorContainer) return;

    quillInstance = new Quill('#note-editor', {
        theme: 'snow',
        placeholder: 'Start writing...',
        modules: {
            toolbar: [
                [{ 'header': [1, 2, 3, false] }],
                ['bold', 'italic', 'underline'],
                [{ 'list': 'ordered' }, { 'list': 'bullet' }],
                ['link', 'image'],
                ['clean']
            ]
        }
    });

    quillInstance.on('text-change', () => {
        markAsUnsaved();
    });
}

function markAsUnsaved() {
    hasUnsavedChanges = true;
    setAutosaveStatus('unsaved');
}

function setAutosaveStatus(status) {
    const indicator = document.getElementById('autosave-indicator');
    if (!indicator) return;

    const dot = indicator.querySelector('.indicator-dot');
    const text = indicator.querySelector('.indicator-text');
    if (!dot || !text) return;

    dot.className = 'indicator-dot';
    switch(status) {
        case 'saving':
            dot.classList.add('saving');
            text.textContent = 'Saving...';
            break;
        case 'saved':
            dot.classList.add('saved');
            text.textContent = 'Saved';
            break;
        case 'unsaved':
            dot.classList.add('unsaved');
            text.textContent = 'Unsaved changes';
            break;
        default:
            text.textContent = 'Ready';
    }
}

function startAutoSave() {
    if (autoSaveInterval) clearInterval(autoSaveInterval);
    autoSaveInterval = setInterval(() => {
        if (hasUnsavedChanges && currentNoteId) {
            saveNote();
        }
    }, 30000);
}

async function createNote() {
    const titleInput = document.getElementById('note-title');
    const title = titleInput ? titleInput.value.trim() : '';

    if (!title) {
        showToast('Please enter a title', 'error');
        return;
    }

    const content = quillInstance ? quillInstance.root.innerHTML : '';
    const categorySelect = document.getElementById('category-select');
    const categoryId = categorySelect ? (categorySelect.value ? parseInt(categorySelect.value) : null) : null;
    const tags = getCurrentTags();

    try {
        const response = await apiCall(`/projects/${currentEditorProjectId}/notes`, {
            method: 'POST',
            body: JSON.stringify({
                title: title,
                content: content,
                category_id: categoryId,
                tags: tags,
            }),
        });

        currentNoteId = response.note.id;
        isNewNote = false;

        window.history.replaceState({}, '', `/project/${currentEditorProjectId}/note/${currentNoteId}`);

        const createSection = document.getElementById('create-note-section');
        if (createSection) createSection.style.display = 'none';

        const exportSection = document.getElementById('export-section');
        if (exportSection) exportSection.style.display = 'flex';

        showToast('Note created! Auto-save enabled', 'success');
        setAutosaveStatus('saved');

        originalNoteData = { title, content, category_id: categoryId, tags };
        hasUnsavedChanges = false;

    } catch (error) {
        showToast('Failed to create note', 'error');
        console.error(error);
    }
}

async function saveNote() {
    if (!hasUnsavedChanges || !currentNoteId) return;

    setAutosaveStatus('saving');

    const titleInput = document.getElementById('note-title');
    const categorySelect = document.getElementById('category-select');

    const title = titleInput ? titleInput.value.trim() : '';
    const content = quillInstance ? quillInstance.root.innerHTML : '';
    const categoryId = categorySelect ? categorySelect.value : '';
    const tags = getCurrentTags();
    const linkedNoteIds = getLinkedNoteIds();

    const payload = {};

    if (title !== originalNoteData.title) payload.title = title;
    if (content !== originalNoteData.content) payload.content = content;
    if (categoryId !== (originalNoteData.category_id ? String(originalNoteData.category_id) : '')) {
        payload.category_id = categoryId ? parseInt(categoryId) : null;
    }
    if (JSON.stringify(tags) !== JSON.stringify(originalNoteData.tags || [])) {
        payload.tags = tags;
    }
    if (JSON.stringify(linkedNoteIds) !== JSON.stringify(originalNoteData.linked_note_ids || [])) {
        payload.linked_note_ids = linkedNoteIds;
    }

    if (Object.keys(payload).length === 0) {
        hasUnsavedChanges = false;
        setAutosaveStatus('saved');
        return;
    }

    try {
        await apiCall(`/notes/${currentNoteId}`, {
            method: 'PUT',
            body: JSON.stringify(payload),
        });

        Object.assign(originalNoteData, payload);
        hasUnsavedChanges = false;
        setAutosaveStatus('saved');
        showToast('Note saved', 'success');
    } catch (error) {
        setAutosaveStatus('unsaved');
        showToast('Failed to save note', 'error');
        console.error(error);
    }
}

function getCurrentTags() {
    const tagsDisplay = document.getElementById('tags-display');
    if (!tagsDisplay) return [];
    const pills = tagsDisplay.querySelectorAll('.tag-pill-editable');
    return Array.from(pills).map(pill => pill.dataset.tag);
}

function getLinkedNoteIds() {
    const list = document.getElementById('linked-notes-list');
    if (!list) return [];
    const items = list.querySelectorAll('.linked-note-item');
    return Array.from(items).map(item => parseInt(item.dataset.linkedId));
}

function renderTags(tags) {
    const display = document.getElementById('tags-display');
    if (!display) return;

    display.innerHTML = tags.map(tag => `
        <span class="tag-pill-editable" data-tag="${escapeHtml(tag)}">
            ${escapeHtml(tag)}
            <span class="tag-remove" data-tag="${escapeHtml(tag)}">&times;</span>
        </span>
    `).join('');

    display.querySelectorAll('.tag-remove').forEach(btn => {
        btn.addEventListener('click', () => {
            const tagToRemove = btn.dataset.tag;
            renderTags(getCurrentTags().filter(t => t !== tagToRemove));
            markAsUnsaved();
        });
    });
}

function addTag(tagName) {
    const trimmed = tagName.trim();
    if (!trimmed) return;

    const currentTags = getCurrentTags();
    if (currentTags.includes(trimmed)) {
        showToast('Tag already exists', 'info');
        return;
    }

    currentTags.push(trimmed);
    renderTags(currentTags);
    markAsUnsaved();
}

function renderLinkedNotes(linkedNotes) {
    const list = document.getElementById('linked-notes-list');
    if (!list) return;

    if (!linkedNotes || linkedNotes.length === 0) {
        list.innerHTML = '<p style="font-size: 0.85rem; color: var(--text-secondary);">No linked notes</p>';
        return;
    }

    list.innerHTML = linkedNotes.map(ln => `
        <div class="linked-note-item" data-linked-id="${ln.id}">
            <span>${escapeHtml(ln.title || 'Untitled')}</span>
            <button class="unlink-btn" data-target-id="${ln.id}">Remove</button>
        </div>
    `).join('');

    list.querySelectorAll('.unlink-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            await unlinkNote(btn.dataset.targetId);
        });
    });
}

async function linkNote(targetNoteId) {
    if (!currentNoteId || !targetNoteId) return;
    try {
        await apiCall(`/notes/${currentNoteId}/link`, {
            method: 'POST',
            body: JSON.stringify({ target_note_id: parseInt(targetNoteId) }),
        });
        showToast('Note linked', 'success');
        await loadNote(currentNoteId);
    } catch (error) {
        showToast('Failed to link note', 'error');
        console.error(error);
    }
}

async function unlinkNote(targetId) {
    if (!currentNoteId) return;
    try {
        await apiCall(`/notes/${currentNoteId}/link/${targetId}`, { method: 'DELETE' });
        showToast('Link removed', 'success');
        await loadNote(currentNoteId);
    } catch (error) {
        showToast('Failed to remove link', 'error');
        console.error(error);
    }
}

function renderAttachments(attachments) {
    const list = document.getElementById('attachments-list');
    if (!list) return;

    if (!attachments || attachments.length === 0) {
        list.innerHTML = '<p style="font-size: 0.85rem; color: var(--text-secondary);">No attachments</p>';
        return;
    }

    list.innerHTML = attachments.map(att => `
        <div class="attachment-item">
            <span>${escapeHtml(att.filename || att.name || 'File')}</span>
            <a href="${att.url || '#'}" download style="font-size: 0.8rem; color: var(--text-secondary);">Download</a>
        </div>
    `).join('');
}

async function uploadFile(file) {
    if (!currentNoteId) {
        showToast('Please save the note before uploading files', 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    const uploadLabel = document.querySelector('.upload-label span');
    if (uploadLabel) {
        uploadLabel.textContent = 'Uploading...';
        uploadLabel.style.pointerEvents = 'none';
    }

    try {
        await fetch(`${API_BASE}/notes/${currentNoteId}/upload`, { method: 'POST', body: formData });
        showToast('File uploaded', 'success');
        await loadNote(currentNoteId);
    } catch (error) {
        showToast('Failed to upload file', 'error');
        console.error(error);
    } finally {
        if (uploadLabel) {
            uploadLabel.textContent = 'Upload File';
            uploadLabel.style.pointerEvents = 'auto';
        }
    }
}

async function exportNote(format) {
    if (!currentNoteId) {
        showToast('Please save the note before exporting', 'error');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/export/${format}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ note_id: currentNoteId }),
        });

        if (!response.ok) throw new Error(`Export failed: ${response.status}`);

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `note-${currentNoteId}.${format}`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);

        showToast(`Exported as ${format.toUpperCase()}`, 'success');
    } catch (error) {
        showToast(`Failed to export as ${format.toUpperCase()}`, 'error');
        console.error(error);
    }
}

function setupEditorListeners() {
    const titleInput = document.getElementById('note-title');
    if (titleInput) titleInput.addEventListener('input', markAsUnsaved);

    const categorySelect = document.getElementById('category-select');
    if (categorySelect) categorySelect.addEventListener('change', markAsUnsaved);

    const tagInput = document.getElementById('tag-input');
    if (tagInput) {
        tagInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ',') {
                e.preventDefault();
                tagInput.value.split(',').map(t => t.trim()).filter(t => t).forEach(addTag);
                tagInput.value = '';
            }
        });
        tagInput.addEventListener('blur', () => {
            if (tagInput.value.trim()) {
                addTag(tagInput.value);
                tagInput.value = '';
            }
        });
    }

    const addLinkBtn = document.getElementById('add-link-btn');
    const linkSelect = document.getElementById('link-note-select');
    if (addLinkBtn && linkSelect) {
        addLinkBtn.addEventListener('click', () => {
            if (linkSelect.value) {
                linkNote(linkSelect.value);
                linkSelect.value = '';
            }
        });
    }

    const fileInput = document.getElementById('file-upload-input');
    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            Array.from(e.target.files).forEach(uploadFile);
            fileInput.value = '';
        });
    }

    document.querySelectorAll('.btn-export').forEach(btn => {
        btn.addEventListener('click', () => exportNote(btn.dataset.format));
    });

    const createNoteBtn = document.getElementById('create-note-btn');
    if (createNoteBtn) {
        createNoteBtn.addEventListener('click', createNote);
    }

    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 's') {
            e.preventDefault();
            saveNote();
        }
    });

    window.addEventListener('beforeunload', (e) => {
        if (hasUnsavedChanges) {
            e.preventDefault();
            e.returnValue = '';
        }
    });
}

// ============================================
// Initialization
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    if (document.querySelector('.dashboard-page')) initDashboard();
    if (document.querySelector('.project-page')) initProjectPage();
    if (document.querySelector('.editor-page')) initEditor();
});