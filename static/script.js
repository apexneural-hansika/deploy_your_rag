/**
 * Agentic RAG - Frontend JavaScript
 * Handles UI interactions, API calls, and real-time updates
 */

// ==================== State Management ====================
let currentQuery = '';
let currentResponse = '';
let queryHistory = [];

// ==================== DOM Elements ====================
const elements = {
    queryForm: document.getElementById('queryForm'),
    queryInput: document.getElementById('queryInput'),
    submitBtn: document.getElementById('submitBtn'),
    responseSection: document.getElementById('responseSection'),
    responseContent: document.getElementById('responseContent'),
    loadingIndicator: document.getElementById('loadingIndicator'),
    historySection: document.getElementById('historySection'),
    historyContent: document.getElementById('historyContent'),
    themeToggle: document.getElementById('themeToggle'),
    clearHistory: document.getElementById('clearHistory'),
    exportJson: document.getElementById('exportJson'),
    exportMarkdown: document.getElementById('exportMarkdown'),
    exportText: document.getElementById('exportText'),
    statusDot: document.getElementById('statusDot'),
    statusText: document.getElementById('statusText'),
    toast: document.getElementById('toast'),
    toastMessage: document.getElementById('toastMessage')
};

// ==================== API Configuration ====================
const API_BASE_URL = window.location.origin;

// ==================== Initialization ====================
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
});

function initializeApp() {
    // Load theme preference
    loadTheme();

    // Check API health
    checkAPIHealth();

    // Load history
    loadHistory();

    // Setup event listeners
    setupEventListeners();

    // Focus on input
    elements.queryInput.focus();
}

// ==================== Event Listeners ====================
function setupEventListeners() {
    elements.queryForm.addEventListener('submit', handleQuerySubmit);
    elements.themeToggle.addEventListener('click', toggleTheme);
    elements.clearHistory.addEventListener('click', clearHistory);
    elements.exportJson.addEventListener('click', () => exportResponse('json'));
    elements.exportMarkdown.addEventListener('click', () => exportResponse('markdown'));
    elements.exportText.addEventListener('click', () => exportResponse('text'));

    // Auto-resize textarea
    elements.queryInput.addEventListener('input', autoResizeTextarea);
}

function autoResizeTextarea() {
    elements.queryInput.style.height = 'auto';
    elements.queryInput.style.height = elements.queryInput.scrollHeight + 'px';
}

// ==================== Query Handling ====================
async function handleQuerySubmit(e) {
    e.preventDefault();

    const query = elements.queryInput.value.trim();
    if (!query) {
        showToast('Please enter a question', 'error');
        return;
    }

    currentQuery = query;

    // Update UI
    elements.submitBtn.disabled = true;
    elements.submitBtn.querySelector('.btn-text').textContent = 'Processing...';
    elements.responseSection.classList.remove('hidden');
    elements.loadingIndicator.classList.remove('hidden');
    elements.responseContent.classList.add('hidden');

    try {
        const response = await fetch(`${API_BASE_URL}/api/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Request failed');
        }

        const data = await response.json();

        if (data.success) {
            currentResponse = data.response;
            displayResponse(data.response);
            loadHistory(); // Refresh history
            showToast('Response received!', 'success');
        } else {
            throw new Error(data.error || 'Unknown error');
        }

    } catch (error) {
        console.error('Query error:', error);
        showToast(error.message, 'error');
        elements.responseContent.textContent = `Error: ${error.message}`;
        elements.responseContent.classList.remove('hidden');
    } finally {
        elements.loadingIndicator.classList.add('hidden');
        elements.submitBtn.disabled = false;
        elements.submitBtn.querySelector('.btn-text').textContent = 'Ask AI';
    }
}

// ==================== Response Display ====================
function displayResponse(text) {
    elements.responseContent.classList.remove('hidden');
    elements.responseContent.textContent = '';

    // Typewriter effect
    let index = 0;
    const words = text.split(' ');

    function typeWord() {
        if (index < words.length) {
            elements.responseContent.textContent += words[index] + ' ';
            index++;
            setTimeout(typeWord, 30);
        }
    }

    typeWord();
}

// ==================== History Management ====================
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/history`);
        const data = await response.json();

        if (data.success && data.history.length > 0) {
            queryHistory = data.history;
            displayHistory(data.history);
            elements.historySection.classList.remove('hidden');
        } else {
            elements.historySection.classList.add('hidden');
        }
    } catch (error) {
        console.error('Failed to load history:', error);
    }
}

function displayHistory(history) {
    elements.historyContent.innerHTML = '';

    // Display in reverse order (newest first)
    const reversedHistory = [...history].reverse();

    reversedHistory.forEach(item => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        historyItem.innerHTML = `
            <div class="history-query">Q: ${escapeHtml(item.query)}</div>
            <div class="history-response">${escapeHtml(item.response)}</div>
            <div class="history-timestamp">${formatTimestamp(item.timestamp)}</div>
        `;

        // Click to load
        historyItem.addEventListener('click', () => {
            elements.queryInput.value = item.query;
            currentResponse = item.response;
            displayResponse(item.response);
            elements.responseSection.classList.remove('hidden');
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });

        elements.historyContent.appendChild(historyItem);
    });
}

async function clearHistory() {
    if (!confirm('Are you sure you want to clear all history?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/api/history`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (data.success) {
            queryHistory = [];
            elements.historySection.classList.add('hidden');
            showToast('History cleared', 'success');
        }
    } catch (error) {
        console.error('Failed to clear history:', error);
        showToast('Failed to clear history', 'error');
    }
}

// ==================== Export Functions ====================
function exportResponse(format) {
    if (!currentResponse) {
        showToast('No response to export', 'error');
        return;
    }

    let content, filename, mimeType;

    switch (format) {
        case 'json':
            content = JSON.stringify({
                query: currentQuery,
                response: currentResponse,
                timestamp: new Date().toISOString()
            }, null, 2);
            filename = 'agentic-rag-response.json';
            mimeType = 'application/json';
            break;

        case 'markdown':
            content = `# Agentic RAG Response\n\n## Query\n${currentQuery}\n\n## Response\n${currentResponse}\n\n---\n*Generated: ${new Date().toLocaleString()}*`;
            filename = 'agentic-rag-response.md';
            mimeType = 'text/markdown';
            break;

        case 'text':
            content = `Query: ${currentQuery}\n\nResponse:\n${currentResponse}\n\nGenerated: ${new Date().toLocaleString()}`;
            filename = 'agentic-rag-response.txt';
            mimeType = 'text/plain';
            break;
    }

    downloadFile(content, filename, mimeType);
    showToast(`Exported as ${format.toUpperCase()}`, 'success');
}

function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

// ==================== Theme Management ====================
function toggleTheme() {
    const body = document.body;
    const currentTheme = body.classList.contains('light-theme') ? 'light' : 'dark';
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

    if (newTheme === 'light') {
        body.classList.add('light-theme');
        elements.themeToggle.querySelector('.theme-icon').textContent = '☀️';
    } else {
        body.classList.remove('light-theme');
        elements.themeToggle.querySelector('.theme-icon').textContent = '🌙';
    }

    localStorage.setItem('theme', newTheme);
    showToast(`Switched to ${newTheme} theme`, 'success');
}

function loadTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';

    if (savedTheme === 'light') {
        document.body.classList.add('light-theme');
        elements.themeToggle.querySelector('.theme-icon').textContent = '☀️';
    }
}

// ==================== API Health Check ====================
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/health`);
        const data = await response.json();

        if (data.web_app === 'healthy') {
            if (data.litserve_api === 'healthy') {
                elements.statusDot.classList.add('connected');
                elements.statusText.textContent = 'Connected';
            } else {
                elements.statusDot.classList.add('error');
                elements.statusText.textContent = 'API Server Offline';
                showToast('LitServe API is not running. Start it with: python server.py', 'error');
            }
        }
    } catch (error) {
        elements.statusDot.classList.add('error');
        elements.statusText.textContent = 'Connection Error';
        console.error('Health check failed:', error);
    }

    // Check again in 30 seconds
    setTimeout(checkAPIHealth, 30000);
}

// ==================== Toast Notifications ====================
function showToast(message, type = 'info') {
    elements.toastMessage.textContent = message;
    elements.toast.classList.add('show');

    // Auto-hide after 3 seconds
    setTimeout(() => {
        elements.toast.classList.remove('show');
    }, 3000);
}

// ==================== Utility Functions ====================
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// ==================== Keyboard Shortcuts ====================
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + Enter to submit
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        elements.queryForm.dispatchEvent(new Event('submit'));
    }

    // Ctrl/Cmd + K to focus input
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        elements.queryInput.focus();
    }
});
