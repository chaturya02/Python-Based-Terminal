/**
 * Python Terminal Web Interface JavaScript for Vercel Deployment
 * Uses REST APIs instead of WebSocket connections
 */

class VercelTerminal {
    constructor() {
        this.currentDirectory = '~';
        this.commandHistory = [];
        this.historyIndex = -1;
        this.aiSuggestionsEnabled = false;
        this.sessionData = {};
        this.apiBase = '/api';
        
        this.initializeElements();
        this.setupEventListeners();
        this.initializeSession();
        this.showWelcomeModal();
    }
    
    initializeElements() {
        // Main elements
        this.terminalOutput = document.getElementById('terminal-output');
        this.terminalInput = document.getElementById('terminal-input');
        this.terminalPrompt = document.getElementById('terminal-prompt');
        this.connectionStatus = document.getElementById('connection-status');
        this.clearBtn = document.getElementById('clear-btn');
        this.aiToggleBtn = document.getElementById('ai-toggle');
        this.aiSuggestionsPanel = document.getElementById('ai-suggestions-panel');
        this.aiSuggestionsContent = document.getElementById('ai-suggestions-content');
        this.welcomeModal = document.getElementById('welcome-modal');
        this.closeModalBtn = document.getElementById('close-modal');
        this.loading = document.getElementById('loading');
        this.errorToast = document.getElementById('error-toast');
        this.errorMessage = document.getElementById('error-message');
    }
    
    setupEventListeners() {
        // Terminal input
        this.terminalInput.addEventListener('keydown', (e) => this.handleKeyDown(e));
        this.terminalInput.addEventListener('input', (e) => this.handleInput(e));
        
        // Control buttons
        this.clearBtn.addEventListener('click', () => this.clearTerminal());
        this.aiToggleBtn.addEventListener('click', () => this.toggleAISuggestions());
        this.closeModalBtn.addEventListener('click', () => this.hideWelcomeModal());
        
        // Focus management
        document.addEventListener('click', (e) => {
            if (!this.aiSuggestionsPanel.contains(e.target) && e.target !== this.aiToggleBtn) {
                this.hideAISuggestions();
            }
        });
        
        // Auto-focus input
        document.addEventListener('click', (e) => {
            if (e.target === document.body || e.target === this.terminalOutput) {
                this.terminalInput.focus();
            }
        });
        
        // Hide error toast after 5 seconds
        setTimeout(() => this.hideErrorToast(), 5000);
    }
    
    async initializeSession() {
        // Initialize the terminal session
        try {
            this.updateConnectionStatus('connected', 'Ready');
            this.addOutput('🚀 Python Terminal loaded on Vercel!', 'success-text');
            this.addOutput('Type "help" for available commands or "ai" for AI features.', 'info-text');
            this.addOutput('💡 Try natural language: "list all files" or "create a new folder called test"', 'info-text');
            
            // Test API connection
            const response = await fetch(`${this.apiBase}/health`);
            if (response.ok) {
                this.addOutput('✅ API connection established', 'success-text');
            } else {
                throw new Error('API health check failed');
            }
        } catch (error) {
            this.addOutput('⚠️ Warning: API connection issues detected', 'warning-text');
            this.updateConnectionStatus('error', 'API Error');
        }
    }
    
    async handleKeyDown(e) {
        switch (e.key) {
            case 'Enter':
                e.preventDefault();
                await this.executeCommand();
                break;
                
            case 'ArrowUp':
                e.preventDefault();
                this.navigateHistory(-1);
                break;
                
            case 'ArrowDown':
                e.preventDefault();
                this.navigateHistory(1);
                break;
                
            case 'Tab':
                e.preventDefault();
                await this.requestCompletions();
                break;
                
            case 'Escape':
                e.preventDefault();
                this.hideAISuggestions();
                break;
        }
    }
    
    async handleInput(e) {
        if (this.aiSuggestionsEnabled && e.target.value.length > 2) {
            await this.requestAISuggestions(e.target.value);
        }
    }
    
    async executeCommand() {
        const command = this.terminalInput.value.trim();
        if (!command) return;
        
        // Add to history
        if (this.commandHistory.length === 0 || this.commandHistory[this.commandHistory.length - 1] !== command) {
            this.commandHistory.push(command);
        }
        this.historyIndex = this.commandHistory.length;
        
        // Display command
        this.addCommandLine(command);
        
        // Clear input
        this.terminalInput.value = '';
        
        // Show loading
        this.showLoading();
        this.updateConnectionStatus('loading', 'Processing...');
        
        try {
            const response = await fetch(`${this.apiBase}/execute`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    command: command,
                    session_data: this.sessionData
                })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const result = await response.json();
            this.handleCommandResult(result);
            
        } catch (error) {
            this.addOutput(`❌ Connection error: ${error.message}`, 'error-text');
            this.showErrorToast(`API Error: ${error.message}`);
            this.updateConnectionStatus('error', 'Connection Error');
        } finally {
            this.hideLoading();
        }
    }
    
    handleCommandResult(data) {
        this.updateConnectionStatus('connected', 'Ready');
        
        // Update session data
        if (data.session_data) {
            this.sessionData = data.session_data;
        }
        
        // Show AI processing if applicable
        if (data.is_ai_generated) {
            this.addOutput(`🤖 AI: ${data.ai_explanation}`, 'ai-explanation');
            this.addOutput(`   → ${data.processed_command}`, 'info-text');
        }
        
        // Show command output
        if (data.output) {
            this.addOutput(data.output, data.error ? 'error-text' : 'output-text');
        }
        
        // Update directory and prompt
        if (data.current_directory) {
            this.currentDirectory = this.extractDirectoryName(data.current_directory);
            this.updatePrompt();
        }
        
        // Handle exit
        if (data.exit) {
            this.addOutput('🔌 Terminal session ended', 'warning-text');
            this.updateConnectionStatus('error', 'Session Ended');
        }
        
        // Show error toast for errors
        if (data.error && data.output) {
            this.showErrorToast(data.output.substring(0, 100));
        }
        
        // Scroll to bottom
        this.scrollToBottom();
    }
    
    async requestCompletions() {
        try {
            const response = await fetch(`${this.apiBase}/complete`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    command: this.terminalInput.value
                })
            });
            
            if (response.ok) {
                const result = await response.json();
                this.handleCompletions(result);
            }
        } catch (error) {
            console.warn('Completion request failed:', error);
        }
    }
    
    handleCompletions(data) {
        const completions = data.completions || [];
        if (completions.length === 0) return;
        
        if (completions.length === 1) {
            // Single completion - auto-complete
            this.terminalInput.value = completions[0] + ' ';
        } else {
            // Multiple completions - show options
            this.addOutput(`💡 Completions: ${completions.join('  ')}`, 'info-text');
            this.scrollToBottom();
        }
    }
    
    async requestAISuggestions(query) {
        if (!this.aiSuggestionsEnabled) return;
        
        try {
            const response = await fetch(`${this.apiBase}/ai-suggestions`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    query: query
                })
            });
            
            if (response.ok) {
                const result = await response.json();
                this.handleAISuggestions(result);
            }
        } catch (error) {
            console.warn('AI suggestions request failed:', error);
        }
    }
    
    handleAISuggestions(data) {
        if (!this.aiSuggestionsEnabled) return;
        
        const suggestions = data.suggestions || [];
        this.aiSuggestionsContent.innerHTML = '';
        
        if (suggestions.length === 0) {
            this.hideAISuggestions();
            return;
        }
        
        suggestions.forEach(suggestion => {
            const suggestionElement = document.createElement('div');
            suggestionElement.className = 'ai-suggestion';
            suggestionElement.innerHTML = `
                <div class="ai-suggestion-query">"${suggestion.query}"</div>
                <div class="ai-suggestion-command">${suggestion.command}</div>
                <div class="ai-suggestion-explanation">${suggestion.explanation}</div>
            `;
            
            suggestionElement.addEventListener('click', () => {
                this.terminalInput.value = suggestion.query;
                this.hideAISuggestions();
                this.terminalInput.focus();
            });
            
            this.aiSuggestionsContent.appendChild(suggestionElement);
        });
        
        this.showAISuggestions();
    }
    
    navigateHistory(direction) {
        if (this.commandHistory.length === 0) return;
        
        this.historyIndex += direction;
        
        if (this.historyIndex < 0) {
            this.historyIndex = 0;
        } else if (this.historyIndex >= this.commandHistory.length) {
            this.historyIndex = this.commandHistory.length;
            this.terminalInput.value = '';
            return;
        }
        
        this.terminalInput.value = this.commandHistory[this.historyIndex];
    }
    
    addCommandLine(command) {
        const commandElement = document.createElement('div');
        commandElement.className = 'output-line command-line';
        commandElement.innerHTML = `<span class="prompt">${this.getPromptText()}</span> <span class="command">${this.escapeHtml(command)}</span>`;
        this.terminalOutput.appendChild(commandElement);
    }
    
    addOutput(text, className = 'output-text') {
        if (!text) return;
        
        const outputElement = document.createElement('div');
        outputElement.className = `output-line ${className}`;
        outputElement.textContent = text;
        this.terminalOutput.appendChild(outputElement);
    }
    
    clearTerminal() {
        this.terminalOutput.innerHTML = '';
        this.addOutput('🧹 Terminal cleared', 'info-text');
        this.terminalInput.focus();
    }
    
    updateConnectionStatus(status, text) {
        this.connectionStatus.textContent = text;
        this.connectionStatus.className = `status ${status}`;
    }
    
    updatePrompt() {
        this.terminalPrompt.textContent = this.getPromptText();
    }
    
    getPromptText() {
        return `user@vercel:${this.currentDirectory}$`;
    }
    
    extractDirectoryName(path) {
        if (!path) return '~';
        const parts = path.replace(/\\/g, '/').split('/');
        return parts[parts.length - 1] || '/';
    }
    
    toggleAISuggestions() {
        this.aiSuggestionsEnabled = !this.aiSuggestionsEnabled;
        this.aiToggleBtn.classList.toggle('active', this.aiSuggestionsEnabled);
        
        if (!this.aiSuggestionsEnabled) {
            this.hideAISuggestions();
        }
        
        this.addOutput(`🤖 AI suggestions ${this.aiSuggestionsEnabled ? 'enabled' : 'disabled'}`, 'info-text');
        this.terminalInput.focus();
    }
    
    showAISuggestions() {
        this.aiSuggestionsPanel.classList.remove('hidden');
    }
    
    hideAISuggestions() {
        this.aiSuggestionsPanel.classList.add('hidden');
    }
    
    showWelcomeModal() {
        this.welcomeModal.classList.remove('hidden');
    }
    
    hideWelcomeModal() {
        this.welcomeModal.classList.add('hidden');
        this.terminalInput.focus();
    }
    
    showLoading() {
        this.loading.classList.remove('hidden');
    }
    
    hideLoading() {
        this.loading.classList.add('hidden');
    }
    
    showErrorToast(message) {
        this.errorMessage.textContent = message;
        this.errorToast.classList.remove('hidden');
        
        // Auto-hide after 5 seconds
        setTimeout(() => this.hideErrorToast(), 5000);
    }
    
    hideErrorToast() {
        this.errorToast.classList.add('hidden');
    }
    
    scrollToBottom() {
        this.terminalOutput.scrollTop = this.terminalOutput.scrollHeight;
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize terminal when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.terminal = new VercelTerminal();
    
    // Focus input initially
    setTimeout(() => {
        const input = document.getElementById('terminal-input');
        if (input) {
            input.focus();
        }
    }, 100);
});