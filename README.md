# Python Terminal

A fully functional command terminal that mimics real system terminal behavior, built with Python and enhanced with AI-powered natural language processing using Google's Gemini API.

## 🌐 Live Demo

**Try it now:** [https://python-terminal.vercel.app/](https://python-terminal.vercel.app/)
**Video Explanation:** [Click here](https://drive.google.com/file/d/1ni1U8FePjCpwhd62-s77XK_8mJdbyvie/view?usp=sharing)

## ✨ Features

- **Natural Language Processing**: Execute commands using plain English (powered by Google Gemini AI)
- **Standard Terminal Commands**: Support for common Unix/Linux commands
- **Enhanced File Operations**: mkdir, cd, rm, cat, ls with advanced options
- **Command History**: Navigate through previous commands using arrow keys
- **Recycle Bin**: Safe file deletion with restore capability
- **IST Timezone Support**: Date and time commands show Indian Standard Time
- **Responsive Web Interface**: Dark terminal theme with syntax highlighting
- **Dual Deployment**: Both local CLI and web-based interfaces

## 🚀 Quick Start

### Option 1: Use Live Demo (Recommended)
Simply visit: [https://python-terminal.vercel.app/](https://python-terminal.vercel.app/)

### Option 2: Local Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Python-Term
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key**
   - Edit `config.ini` and add your Google Gemini API key:
   ```ini
   [DEFAULT]
   GEMINI_API_KEY = your_actual_api_key_here
   ```

4. **Run locally**
   
   **CLI Version:**
   ```bash
   python main.py
   ```
   
   **Web Version:**
   ```bash
   cd web
   python app.py
   ```
   Then visit `http://localhost:5000`

## 📋 Supported Commands

### Basic Navigation
- `ls` / `ls -la` - List directory contents
- `cd <path>` - Change directory
- `pwd` - Print working directory
- `mkdir <name>` - Create directory
- `cd ..` - Go to parent directory

### File Operations
- `cat <file>` - Display file contents
- `rm <file>` - Remove file (moves to recycle bin)
- `rm -rf <dir>` - Remove directory recursively

### System Information
- `date` - Show current date/time (IST)
- `whoami` - Show current user
- `uname` - Show system information
- `ps` - List running processes

### Terminal Features
- `history` - Show command history
- `clear` - Clear terminal screen
- `help` - Show available commands
- `exit` - Exit terminal

### Recycle Bin
- `recycle list` - Show items in recycle bin
- `recycle restore <file>` - Restore file from recycle bin
- `recycle empty` - Empty recycle bin

### Natural Language Examples
- "create a new folder called projects"
- "show me the contents of this directory"
- "delete the old backup files"
- "go to the home directory"
- "what's the current time?"

## 🏗️ Architecture

### Serverless Deployment (Vercel)
- **Backend**: `api/index.py` - Serverless function using `BaseHTTPRequestHandler`
- **Terminal Logic**: `api/terminal.py` - Simplified command processor
- **Frontend**: `public/` - Static HTML/CSS/JS files using REST API

### Local Development
- **CLI Interface**: `main.py` - Command-line terminal interface
- **Web Interface**: `web/app.py` - Flask + Socket.IO server
- **Core Logic**: `terminal/` - Modular command processing package
- File system operations (ls, cd, mkdir, cat, rm)
- System monitoring (ps, date, whoami, uname)
- Command history and auto-completion

#### Option 2: Local Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd Python-Term
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your Google API key
   ```

4. **Run the terminal:**
   ```bash
   # CLI mode (default)
   python main.py
   
   # Web interface
   python web/app.py
   
   # Single command execution
   python main.py -c "ls -la"
   
   # Batch mode
   python main.py -f commands.txt
   ```

## 🖥️ Usage Examples

### Basic Commands
```bash
# File operations
ls -la                          # List all files with details
mkdir projects                  # Create directory
cp file.txt backup.txt          # Copy file
rm *.tmp                        # Remove temporary files
find . -name "*.py"            # Find Python files

# System monitoring
ps -aux                        # List all processes
top                            # System resource monitor
kill 1234                      # Terminate process

# Navigation
cd ~/Documents                 # Change directory
pwd                           # Print working directory
cd ..                         # Go to parent directory
```

### AI Natural Language Queries 🤖
```bash
# Natural language → Terminal commands
"list all files in this directory"     → ls -la
"create a new folder called projects"  → mkdir projects
"find all python files"               → find . -name '*.py'
"show me what's in the config file"   → cat config.txt
"go to the parent directory"          → cd ..
"copy readme.txt to backup.txt"       → cp readme.txt backup.txt
"remove all temporary files"          → rm temp*
"show running processes"               → ps -aux
"check system resources"              → top
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file with the following variables:

```env
# Google AI API key for natural language processing
GOOGLE_API_KEY=your_google_api_key_here

# Terminal configuration
TERMINAL_HISTORY_SIZE=1000
TERMINAL_PROMPT_STYLE=modern

# Web interface configuration
WEB_PORT=5000
```

### Command Line Options

#### CLI Mode
```bash
python main.py [OPTIONS]

Options:
  -c, --command TEXT     Execute a single command and exit
  -f, --file TEXT        Execute commands from file
  --debug               Enable debug mode with verbose logging
  --restricted          Run in restricted mode (limited commands)
  --no-banner           Suppress the welcome banner
  --version             Show version information
```

#### Web Mode
```bash
python web/app.py [OPTIONS]

Options:
  --host TEXT           Host to bind to (default: 127.0.0.1)
  --port INTEGER        Port to bind to (default: 5000)
  --debug               Enable debug mode
```

## 🌐 Web Interface

The web interface provides a modern, browser-based terminal experience:

### Features
- **Real-time Terminal**: WebSocket-based communication for instant responses
- **AI Integration**: Built-in AI suggestions panel
- **Modern UI**: Dark theme with syntax highlighting
- **Responsive Design**: Works on desktop and mobile devices
- **Session Management**: Multiple terminal sessions support

### Starting the Web Interface
```bash
# Start with default settings
python web/app.py

# Custom host and port
python web/app.py --host 0.0.0.0 --port 8080

# Debug mode
python web/app.py --debug
```

Then open your browser to `http://localhost:5000`

## 🔒 Security

### Safety Features
- **Command Validation**: Input sanitization and validation
- **Dangerous Command Blocking**: Automatic blocking of potentially harmful operations
- **Restricted Mode**: Limited command set for secure environments
- **Path Traversal Protection**: Prevention of directory traversal attacks
- **AI Safety Checks**: AI-generated commands are verified for safety

### Restricted Mode
Run in restricted mode for enhanced security:
```bash
python main.py --restricted
```

Restricted mode only allows safe commands like:
- File viewing: ls, cat, head, tail
- Navigation: cd, pwd
- Information: whoami, which, help
- System info: env (read-only)

## 🤖 AI Features

### Setup
1. Get a Google AI API key from [Google AI Studio](https://aistudio.google.com/)
2. Set the `GOOGLE_API_KEY` environment variable
3. AI features will be automatically enabled

### Natural Language Processing
The AI system can understand and convert natural language queries to terminal commands:

- **Context Awareness**: Understands file operations, navigation, and system commands
- **Safety First**: Rejects dangerous operations automatically
- **Confidence Scoring**: Only executes high-confidence translations
- **Learning Examples**: Trained on common terminal usage patterns

### AI Commands
```bash
ai                    # Show AI help and examples
help ai              # Same as above
```

## 📁 Project Structure

```
Python-Term/
├── terminal/              # Core terminal package
│   ├── core/             # Core functionality
│   │   ├── processor.py  # Command processor
│   │   └── __init__.py
│   ├── commands/         # Command implementations
│   │   ├── file_ops.py   # File operations
│   │   ├── system_ops.py # System operations
│   │   └── __init__.py
│   ├── utils/            # Utilities
│   │   ├── ai_processor.py      # AI integration
│   │   ├── completion.py        # Auto-completion
│   │   ├── error_handler.py     # Error handling
│   │   ├── exceptions.py        # Custom exceptions
│   │   └── __init__.py
│   ├── cli.py           # CLI interface
│   └── __init__.py
├── web/                 # Web interface
│   ├── templates/       # HTML templates
│   │   └── terminal.html
│   ├── static/          # CSS and JavaScript
│   │   ├── terminal.css
│   │   └── terminal.js
│   └── app.py          # Flask application
├── main.py             # Main entry point
├── requirements.txt    # Python dependencies
├── .env.example       # Environment variables template
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## 🧪 Testing

### Manual Testing
```bash
# Test basic commands
python main.py -c "pwd"
python main.py -c "ls"
python main.py -c "echo 'Hello World'"

# Test AI features (requires API key)
python main.py -c "list all files"

# Test web interface
python web/app.py
# Open browser to http://localhost:5000

# Test restricted mode
python main.py --restricted
```

### Batch Testing
Create a `test_commands.txt` file:
```
pwd
ls
echo "Testing batch mode"
mkdir test_dir
cd test_dir
pwd
cd ..
rmdir test_dir
```

Run batch tests:
```bash
python main.py -f test_commands.txt
```

## 🐛 Troubleshooting

### Common Issues

1. **AI Features Not Working**
   - Check that `GOOGLE_API_KEY` is set correctly
   - Verify API key has proper permissions
   - Check internet connectivity

2. **Web Interface Not Loading**
   - Ensure Flask and Flask-SocketIO are installed
   - Check port availability
   - Try different port: `python web/app.py --port 8080`

3. **Permission Errors**
   - On Windows: Run as Administrator if needed
   - On Unix: Use `sudo` for system operations
   - Check file/directory permissions

4. **Command Not Found**
   - Use `help` to see available commands
   - Check for typos in command names
   - Try AI natural language if enabled

### Debug Mode
Enable debug mode for detailed logging:
```bash
python main.py --debug
python web/app.py --debug
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

### Development Setup
1. Fork the repository
2. Create a virtual environment
3. Install dependencies: `pip install -r requirements.txt`
4. Make your changes
5. Test thoroughly
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Google Gemini API** for AI natural language processing
- **Prompt Toolkit** for advanced CLI features
- **Flask & Socket.IO** for web interface
- **psutil** for system monitoring
- **colorama** for cross-platform colored output

## 📧 Support

For support, questions, or feature requests:
- Open an issue on GitHub
- Check the troubleshooting section above
- Use `help` command within the terminal

## 🌐 Try It Now!

**Live Demo**: [https://python-terminal.vercel.app/](https://python-terminal.vercel.app/)

Experience the full power of AI-enhanced terminal commands right in your browser!

---

**Python Terminal** - Making command-line interfaces intelligent and user-friendly! 🚀
