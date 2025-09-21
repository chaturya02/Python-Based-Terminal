class Terminal {
    constructor() {
        this.socket = io();
        this.commandInput = document.getElementById('command-input');
        this.output = document.getElementById('output');
        this.prompt = document.getElementById('prompt');
        this.commandHistory = [];
        this.historyIndex = -1;
        
        this.init();
    }
    
    init() {
        this.setupSocketListeners();
        this.setupEventListeners();
        this.focusInput();
    }
    
    setupSocketListeners() {
        this.socket.on('connect', () => {
            this.addOutput('Connected to Python Terminal', 'success');
            this.addOutput('Type "help" for available commands\n', 'info');
        });
        
        this.socket.on('disconnect', () => {
            this.addOutput('Disconnected from server', 'error');
        });
        
        this.socket.on('response', (data) => {
            if (data.output) {
                this.addOutput(data.output, data.error ? 'error' : '');
            }
            
            if (data.cwd) {
                this.updatePrompt(data.cwd);
            }
        });
        
        this.socket.on('connected', (data) => {
            this.addOutput(data.data, 'success');
        });
    }
    
    setupEventListeners() {
        this.commandInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                this.executeCommand();
            } else if (e.key === 'ArrowUp') {
                e.preventDefault();
                this.navigateHistory('up');
            } else if (e.key === 'ArrowDown') {
                e.preventDefault();
                this.navigateHistory('down');
            } else if (e.ctrlKey && e.key === 'c') {
                e.preventDefault();
                this.addOutput('^C');
                this.commandInput.value = '';
            } else if (e.ctrlKey && e.key === 'l') {
                e.preventDefault();
                this.clearTerminal();
            }
        });
        
        // Keep focus on input
        document.addEventListener('click', () => {
            this.focusInput();
        });
        
        // Prevent losing focus
        this.commandInput.addEventListener('blur', () => {
            setTimeout(() => this.focusInput(), 100);
        });
    }
    
    executeCommand() {
        const command = this.commandInput.value.trim();
        
        if (command) {
            // Add to history
            this.commandHistory.push(command);
            this.historyIndex = this.commandHistory.length;
            
            // Display command
            this.addOutput(`${this.prompt.textContent}${command}`);
            
            // Handle clear command locally
            if (command.toLowerCase() === 'clear') {
                this.clearTerminal();
                this.commandInput.value = '';
                return;
            }
            
            // Send to server
            this.socket.emit('command', { command: command });
        }
        
        this.commandInput.value = '';
    }
    
    addOutput(text, className = '') {
        const line = document.createElement('div');
        line.className = `output-line ${className}`;
        line.textContent = text;
        this.output.appendChild(line);
        this.scrollToBottom();
    }
    
    clearTerminal() {
        this.output.innerHTML = '';
    }
    
    updatePrompt(cwd) {
        const shortPath = this.getShortPath(cwd);
        this.prompt.textContent = `user@python-terminal:${shortPath}$ `;
    }
    
    getShortPath(path) {
        if (path === '/') return '~';
        const parts = path.split('/');
        if (parts.length > 3) {
            return `.../${parts.slice(-2).join('/')}`;
        }
        return path;
    }
    
    navigateHistory(direction) {
        if (direction === 'up' && this.historyIndex > 0) {
            this.historyIndex--;
            this.commandInput.value = this.commandHistory[this.historyIndex];
        } else if (direction === 'down') {
            if (this.historyIndex < this.commandHistory.length - 1) {
                this.historyIndex++;
                this.commandInput.value = this.commandHistory[this.historyIndex];
            } else {
                this.historyIndex = this.commandHistory.length;
                this.commandInput.value = '';
            }
        }
    }
    
    scrollToBottom() {
        const terminal = document.querySelector('.terminal');
        terminal.scrollTop = terminal.scrollHeight;
    }
    
    focusInput() {
        this.commandInput.focus();
    }
}

// Initialize terminal when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new Terminal();
});