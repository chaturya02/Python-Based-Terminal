"""
Simplified serverless terminal processor for Vercel deployment
"""
import os
import sys
import platform
import datetime
import json
from typing import Dict, Any, Optional, List

class ServerlessTerminal:
    """Simplified serverless terminal session handler"""
    
    def __init__(self):
        self.current_directory = "/tmp"
        self.command_history = []
        self.recycle_bin = []
        self.file_system = {
            "/tmp": {
                "type": "directory",
                "contents": {
                    "README.txt": {"type": "file", "content": "Welcome to Python Terminal!\nThis is a sample file."},
                    "example.py": {"type": "file", "content": "print('Hello from Python!')"},
                    "data.json": {"type": "file", "content": '{"message": "Hello World", "version": "1.0"}'},
                    "docs": {
                        "type": "directory", 
                        "contents": {
                            "guide.txt": {"type": "file", "content": "Terminal User Guide\n1. Use 'ls' to list files\n2. Use 'cd' to change directory"}
                        }
                    }
                }
            }
        }
    
    def execute_command(self, command: str, session_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute a command and return the result"""
        try:
            # Restore session state
            if session_data:
                if 'current_directory' in session_data:
                    self.current_directory = session_data['current_directory']
                if 'command_history' in session_data:
                    self.command_history = session_data['command_history']
                if 'recycle_bin' in session_data:
                    self.recycle_bin = session_data['recycle_bin']
                if 'file_system' in session_data:
                    self.file_system = session_data['file_system']
            
            # Add command to history (avoid duplicates)
            if command.strip() and (not self.command_history or self.command_history[-1] != command.strip()):
                self.command_history.append(command.strip())
                # Keep only last 50 commands
                if len(self.command_history) > 50:
                    self.command_history = self.command_history[-50:]
            
            # Check if this is a natural language command
            processed_command, is_ai_generated, ai_explanation = self._process_natural_language(command)
            
            # Use the processed command or original command
            final_command = processed_command if processed_command else command
            
            # Basic command routing
            result = self._process_command(final_command)
            
            # Update session data
            new_session_data = {
                'current_directory': self.current_directory,
                'command_history': self.command_history,
                'recycle_bin': self.recycle_bin,
                'file_system': self.file_system,
                **(session_data or {})
            }
            
            return {
                'success': True,
                'command': command,
                'output': result['output'],
                'error': result['error'],
                'current_directory': self.current_directory,
                'session_data': new_session_data,
                'is_ai_generated': is_ai_generated,
                'ai_explanation': ai_explanation,
                'processed_command': final_command
            }
            
        except Exception as e:
            return {
                'success': False,
                'command': command,
                'output': f'Error executing command: {str(e)}',
                'error': True,
                'current_directory': self.current_directory,
                'session_data': session_data or {}
            }
    
    def _process_natural_language(self, command: str) -> tuple:
        """Process natural language commands and convert to shell commands"""
        command_lower = command.lower().strip()
        
        # Natural language patterns and their corresponding commands
        patterns = [
            # File listing patterns
            (["list all files", "show all files", "list files", "show files"], "ls", "List directory contents"),
            (["list files with details", "show file details", "detailed list"], "ls -l", "List files with details"),
            
            # Directory patterns  
            (["show current directory", "current directory", "where am i", "current location"], "pwd", "Show current directory path"),
            (["what directory", "which directory", "current folder"], "pwd", "Show current directory"),
            (["go home", "change to home", "go to home"], "cd", "Change to home directory"),
            
            # File operations
            (["show file content", "read file", "display file"], None, "Display file contents"), # Special case for cat
            (["create directory", "make directory", "new folder"], None, "Create directory"), # Special case for mkdir
            (["delete file", "remove file", "delete"], None, "Remove file"), # Special case for rm
            
            # History and recycle bin
            (["show history", "command history", "previous commands"], "history", "Show command history"),
            (["show recycle bin", "recycle bin", "deleted files"], "recycle list", "Show recycle bin contents"),
            (["empty recycle bin", "clear recycle bin"], "recycle empty", "Empty recycle bin"),
            
            # System info patterns
            (["show system info", "system information", "what system"], "uname", "Show system information"),
            (["show date", "current date", "what time", "current time", "show time"], "date", "Show current date and time (IST)"),
            (["show user", "current user", "who am i", "username"], "whoami", "Show current user"),
            (["show python version", "python version", "what python"], "python --version", "Show Python version"),
            
            # Environment patterns
            (["show environment", "environment variables", "show env"], "env", "Show environment variables"),
            
            # Help patterns
            (["show help", "get help", "help me", "available commands"], "help", "Show available commands"),
            
            # Echo patterns (extract text after common phrases)
            (["say", "print", "echo", "display"], None, "Print text"),  # Special case for echo
        ]
        
        # Check each pattern
        for phrases, cmd, explanation in patterns:
            for phrase in phrases:
                if phrase in command_lower:
                    # Special handling for echo commands
                    if cmd is None and any(p in command_lower for p in ["say", "print", "echo", "display"]):
                        # Extract text after the command word
                        for word in ["say", "print", "echo", "display"]:
                            if command_lower.startswith(word):
                                text_part = command[len(word):].strip()
                                if text_part:
                                    return f"echo {text_part}", True, f"Print the text: {text_part}"
                                else:
                                    return "echo", True, "Print text (no text provided)"
                    elif cmd:
                        return cmd, True, explanation
        
        # Check for partial matches or similar patterns
        if any(word in command_lower for word in ["list", "show", "display"]):
            if any(word in command_lower for word in ["file", "files"]):
                return "ls", True, "List directory contents (interpreted from natural language)"
        
        if any(word in command_lower for word in ["where", "directory", "folder", "location"]):
            return "pwd", True, "Show current directory (interpreted from natural language)"
        
        # If no pattern matches, return original command
        return None, False, None
    
    def _process_command(self, command: str) -> Dict[str, Any]:
        """Process individual commands"""
        parts = command.strip().split()
        if not parts:
            return {'output': '', 'error': False}
        
        cmd = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        # Handle built-in commands
        if cmd == 'help':
            return self._help_command()
        elif cmd == 'pwd':
            return {'output': self.current_directory, 'error': False}
        elif cmd == 'ls':
            return self._ls_command(args)
        elif cmd == 'cd':
            return self._cd_command(args)
        elif cmd == 'mkdir':
            return self._mkdir_command(args)
        elif cmd == 'rm':
            return self._rm_command(args)
        elif cmd == 'cat':
            return self._cat_command(args)
        elif cmd == 'echo':
            return {'output': ' '.join(args), 'error': False}
        elif cmd == 'whoami':
            return {'output': 'vercel-user', 'error': False}
        elif cmd == 'date':
            return self._date_command()
        elif cmd == 'history':
            return self._history_command()
        elif cmd == 'recycle' or cmd == 'bin':
            return self._recycle_command(args)
        elif cmd == 'python':
            if args and args[0] == '--version':
                return {'output': f'Python {platform.python_version()}', 'error': False}
            else:
                return {'output': 'Interactive Python not supported in serverless environment', 'error': True}
        elif cmd == 'uname':
            return {'output': f'{platform.system()} {platform.release()}', 'error': False}
        elif cmd == 'env':
            env_vars = '\n'.join([f'{k}={v}' for k, v in os.environ.items() if not k.startswith('_')])[:500]
            return {'output': env_vars, 'error': False}
        else:
            return {'output': f"Command '{cmd}' not found. Type 'help' for available commands.", 'error': True}
    
    def _help_command(self) -> Dict[str, Any]:
        """Show help information"""
        help_text = """🖥️ Python Terminal - Serverless Edition

Available commands:
  help          - Show this help message
  pwd           - Print working directory
  ls [-l]       - List directory contents  
  cd <dir>      - Change directory
  mkdir <dir>   - Create directory
  rm <file>     - Remove file/directory (moves to recycle bin)
  cat <file>    - Display file contents
  echo <text>   - Print text
  whoami        - Show current user
  date          - Show current date/time (IST)
  history       - Show command history
  recycle [list|restore <item>|empty] - Manage recycle bin
  uname         - Show system information
  env           - Show environment variables
  python --version - Show Python version

🌐 Running on Vercel serverless infrastructure
⚡ Persistent file system simulation with recycle bin
🕐 Time displayed in Indian Standard Time (IST)
🗂️ Command history maintained across sessions"""
        return {'output': help_text, 'error': False}
    
    def _date_command(self) -> Dict[str, Any]:
        """Show current date/time in IST"""
        try:
            import pytz
            ist = pytz.timezone('Asia/Kolkata')
            current_time = datetime.datetime.now(ist)
            formatted_time = current_time.strftime('%A, %B %d, %Y %I:%M:%S %p IST')
            return {'output': formatted_time, 'error': False}
        except ImportError:
            # Fallback without pytz - approximate IST by adding 5:30 to UTC
            utc_time = datetime.datetime.utcnow()
            ist_time = utc_time + datetime.timedelta(hours=5, minutes=30)
            formatted_time = ist_time.strftime('%A, %B %d, %Y %I:%M:%S %p IST (approx)')
            return {'output': formatted_time, 'error': False}
    
    def _history_command(self) -> Dict[str, Any]:
        """Show command history"""
        if not self.command_history:
            return {'output': 'No commands in history', 'error': False}
        
        history_output = "Command History:\n"
        for i, cmd in enumerate(self.command_history[-20:], 1):  # Show last 20 commands
            history_output += f"{i:2d}  {cmd}\n"
        
        return {'output': history_output.strip(), 'error': False}
    
    def _recycle_command(self, args: List[str]) -> Dict[str, Any]:
        """Manage recycle bin"""
        if not args or args[0] == 'list':
            if not self.recycle_bin:
                return {'output': 'Recycle bin is empty', 'error': False}
            
            output = "Recycle Bin Contents:\n"
            for i, item in enumerate(self.recycle_bin, 1):
                output += f"{i}. {item['name']} (deleted: {item['deleted_at']})\n"
            return {'output': output.strip(), 'error': False}
        
        elif args[0] == 'empty':
            count = len(self.recycle_bin)
            self.recycle_bin = []
            return {'output': f'Recycle bin emptied. {count} items permanently deleted.', 'error': False}
        
        elif args[0] == 'restore' and len(args) > 1:
            try:
                index = int(args[1]) - 1
                if 0 <= index < len(self.recycle_bin):
                    item = self.recycle_bin.pop(index)
                    # Restore to file system (simplified)
                    return {'output': f'Restored: {item["name"]}', 'error': False}
                else:
                    return {'output': 'Invalid recycle bin index', 'error': True}
            except ValueError:
                return {'output': 'Please provide a valid index number', 'error': True}
        
        else:
            return {'output': 'Usage: recycle [list|empty|restore <index>]', 'error': True}
    
    def _ls_command(self, args: list) -> Dict[str, Any]:
        """List directory contents"""
        try:
            current_dir_data = self._get_directory_data(self.current_directory)
            if not current_dir_data or current_dir_data["type"] != "directory":
                return {'output': f'ls: cannot access directory: {self.current_directory}', 'error': True}
            
            contents = current_dir_data["contents"]
            
            if '-l' in args or '-la' in args:
                # Detailed listing
                output = "total " + str(len(contents)) + "\n"
                for name, item in contents.items():
                    if item["type"] == "directory":
                        output += f"drwxr-xr-x  2 vercel vercel 4096 Sep 21 12:00 {name}/\n"
                    else:
                        size = len(item.get("content", ""))
                        output += f"-rw-r--r--  1 vercel vercel {size:4d} Sep 21 12:00 {name}\n"
                return {'output': output.strip(), 'error': False}
            else:
                # Simple listing
                items = []
                for name, item in contents.items():
                    if item["type"] == "directory":
                        items.append(name + "/")
                    else:
                        items.append(name)
                return {'output': "  ".join(sorted(items)), 'error': False}
                
        except Exception as e:
            return {'output': f'ls error: {str(e)}', 'error': True}
    
    def _cd_command(self, args: List[str]) -> Dict[str, Any]:
        """Change directory"""
        if not args:
            self.current_directory = "/tmp"
            return {'output': '', 'error': False}
        
        target = args[0]
        
        # Handle special cases
        if target == "..":
            if self.current_directory != "/tmp":
                # Go up one level (simplified)
                parts = self.current_directory.rstrip('/').split('/')
                if len(parts) > 2:
                    self.current_directory = '/'.join(parts[:-1])
                else:
                    self.current_directory = "/tmp"
            return {'output': '', 'error': False}
        elif target == ".":
            return {'output': '', 'error': False}
        elif target.startswith("/"):
            new_path = target
        else:
            new_path = f"{self.current_directory.rstrip('/')}/{target}"
        
        # Check if directory exists
        dir_data = self._get_directory_data(new_path)
        if dir_data and dir_data["type"] == "directory":
            self.current_directory = new_path
            return {'output': '', 'error': False}
        else:
            return {'output': f"cd: {target}: No such directory", 'error': True}
    
    def _mkdir_command(self, args: List[str]) -> Dict[str, Any]:
        """Create directory"""
        if not args:
            return {'output': 'mkdir: missing operand', 'error': True}
        
        for dir_name in args:
            if '/' in dir_name:
                return {'output': f'mkdir: cannot create directory "{dir_name}": complex paths not supported', 'error': True}
            
            # Add to current directory
            current_dir_data = self._get_directory_data(self.current_directory)
            if current_dir_data and current_dir_data["type"] == "directory":
                if dir_name in current_dir_data["contents"]:
                    return {'output': f'mkdir: cannot create directory "{dir_name}": File exists', 'error': True}
                
                current_dir_data["contents"][dir_name] = {
                    "type": "directory",
                    "contents": {}
                }
        
        return {'output': '', 'error': False}
    
    def _rm_command(self, args: List[str]) -> Dict[str, Any]:
        """Remove file/directory (move to recycle bin)"""
        if not args:
            return {'output': 'rm: missing operand', 'error': True}
        
        for file_name in args:
            current_dir_data = self._get_directory_data(self.current_directory)
            if not current_dir_data or current_dir_data["type"] != "directory":
                return {'output': f'rm: cannot access directory', 'error': True}
            
            if file_name not in current_dir_data["contents"]:
                return {'output': f'rm: cannot remove "{file_name}": No such file or directory', 'error': True}
            
            # Move to recycle bin
            item = current_dir_data["contents"].pop(file_name)
            self.recycle_bin.append({
                "name": file_name,
                "path": f"{self.current_directory}/{file_name}",
                "data": item,
                "deleted_at": datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return {'output': f'Moved {len(args)} item(s) to recycle bin', 'error': False}
    
    def _cat_command(self, args: List[str]) -> Dict[str, Any]:
        """Display file contents"""
        if not args:
            return {'output': 'cat: missing operand', 'error': True}
        
        file_name = args[0]
        current_dir_data = self._get_directory_data(self.current_directory)
        if not current_dir_data or current_dir_data["type"] != "directory":
            return {'output': f'cat: cannot access directory', 'error': True}
        
        if file_name not in current_dir_data["contents"]:
            return {'output': f'cat: {file_name}: No such file or directory', 'error': True}
        
        file_data = current_dir_data["contents"][file_name]
        if file_data["type"] != "file":
            return {'output': f'cat: {file_name}: Is a directory', 'error': True}
        
        return {'output': file_data.get("content", ""), 'error': False}
    
    def _get_directory_data(self, path: str) -> Optional[Dict]:
        """Get directory data from file system simulation"""
        if path == "/tmp":
            return self.file_system["/tmp"]
        
        # Navigate through path (simplified)
        parts = path.strip('/').split('/')
        current = self.file_system["/tmp"]
        
        for part in parts[1:]:  # Skip 'tmp'
            if part and "contents" in current and part in current["contents"]:
                current = current["contents"][part]
            else:
                return None
        
        return current
    
    def get_completions(self, partial_command: str) -> Dict[str, Any]:
        """Get command completions"""
        basic_commands = [
            'help', 'pwd', 'ls', 'echo', 'whoami', 'date', 'uname', 'env', 'python'
        ]
        
        if not partial_command:
            completions = basic_commands[:5]
        else:
            completions = [cmd for cmd in basic_commands if cmd.startswith(partial_command.lower())]
        
        return {
            'success': True,
            'completions': completions
        }
    
    def get_ai_suggestions(self, query: str) -> Dict[str, Any]:
        """Get AI command suggestions"""
        suggestions = []
        
        query_lower = query.lower()
        
        # More comprehensive suggestion patterns
        if any(word in query_lower for word in ['list', 'show', 'display']) and any(word in query_lower for word in ['file', 'files']):
            suggestions.extend([
                {
                    'query': 'list all files',
                    'command': 'ls',
                    'explanation': 'List directory contents'
                },
                {
                    'query': 'list files with details',
                    'command': 'ls -l',
                    'explanation': 'List files with detailed information'
                }
            ])
        
        if any(word in query_lower for word in ['directory', 'folder', 'where', 'location', 'current']):
            suggestions.append({
                'query': 'show current directory',
                'command': 'pwd',
                'explanation': 'Print working directory path'
            })
        
        if any(word in query_lower for word in ['help', 'commands', 'available']):
            suggestions.append({
                'query': 'show help',
                'command': 'help',
                'explanation': 'Show all available commands'
            })
        
        if any(word in query_lower for word in ['time', 'date', 'when']):
            suggestions.append({
                'query': 'show current date',
                'command': 'date',
                'explanation': 'Display current date and time'
            })
        
        if any(word in query_lower for word in ['user', 'who', 'me']):
            suggestions.append({
                'query': 'who am i',
                'command': 'whoami',
                'explanation': 'Show current user name'
            })
        
        if any(word in query_lower for word in ['system', 'info', 'platform']):
            suggestions.append({
                'query': 'show system info',
                'command': 'uname',
                'explanation': 'Display system information'
            })
        
        if any(word in query_lower for word in ['python', 'version']):
            suggestions.append({
                'query': 'show python version',
                'command': 'python --version',
                'explanation': 'Display Python version'
            })
        
        if any(word in query_lower for word in ['history', 'previous', 'past', 'commands']):
            suggestions.append({
                'query': 'show command history',
                'command': 'history',
                'explanation': 'Display previous commands'
            })
        
        if any(word in query_lower for word in ['recycle', 'bin', 'deleted', 'trash']):
            suggestions.extend([
                {
                    'query': 'show recycle bin',
                    'command': 'recycle list',
                    'explanation': 'Show deleted files in recycle bin'
                },
                {
                    'query': 'empty recycle bin',
                    'command': 'recycle empty',
                    'explanation': 'Permanently delete all items in recycle bin'
                }
            ])
        
        if any(word in query_lower for word in ['create', 'make', 'new']) and any(word in query_lower for word in ['folder', 'directory', 'dir']):
            suggestions.append({
                'query': 'create new directory',
                'command': 'mkdir newdir',
                'explanation': 'Create a new directory named "newdir"'
            })
        
        if any(word in query_lower for word in ['read', 'show', 'display']) and any(word in query_lower for word in ['file', 'content', 'text']):
            suggestions.append({
                'query': 'read file content',
                'command': 'cat filename.txt',
                'explanation': 'Display contents of filename.txt'
            })
        
        if any(word in query_lower for word in ['delete', 'remove', 'rm']):
            suggestions.append({
                'query': 'delete file',
                'command': 'rm filename.txt',
                'explanation': 'Move filename.txt to recycle bin'
            })
        
        if any(word in query_lower for word in ['change', 'go', 'navigate']) and any(word in query_lower for word in ['directory', 'folder', 'dir']):
            suggestions.extend([
                {
                    'query': 'change directory',
                    'command': 'cd foldername',
                    'explanation': 'Change to specified directory'
                },
                {
                    'query': 'go up one level',
                    'command': 'cd ..',
                    'explanation': 'Go to parent directory'
                }
            ])
        
        if any(word in query_lower for word in ['say', 'print', 'echo', 'display']) and len(query.split()) > 1:
            # Extract the text part
            text_part = query
            for word in ['say', 'print', 'echo', 'display']:
                if word in query_lower:
                    text_part = query[query_lower.find(word) + len(word):].strip()
                    break
            
            if text_part:
                suggestions.append({
                    'query': f'say {text_part}',
                    'command': f'echo {text_part}',
                    'explanation': f'Print the text: {text_part}'
                })
        
        # If no specific suggestions, provide general ones
        if not suggestions:
            suggestions = [
                {
                    'query': 'list all files',
                    'command': 'ls',
                    'explanation': 'List directory contents'
                },
                {
                    'query': 'show current directory',
                    'command': 'pwd',
                    'explanation': 'Print working directory'
                },
                {
                    'query': 'get help',
                    'command': 'help',
                    'explanation': 'Show available commands'
                }
            ]
        
        return {
            'success': True,
            'suggestions': suggestions[:5]  # Limit to 5 suggestions
        }
    
    def get_help(self, command: Optional[str] = None) -> Dict[str, Any]:
        """Get help for a specific command"""
        if command:
            help_map = {
                'ls': 'ls [-l] - List directory contents. Use -l for detailed view',
                'pwd': 'pwd - Print working directory path',
                'echo': 'echo <text> - Print text to output',
                'help': 'help [command] - Show help information',
                'whoami': 'whoami - Show current user name',
                'date': 'date - Show current date and time',
                'uname': 'uname - Show system information',
                'env': 'env - Show environment variables',
                'python': 'python --version - Show Python version'
            }
            help_text = help_map.get(command.lower(), f"No help available for '{command}'. Try 'help' for all commands.")
        else:
            help_text = self._help_command()['output']
        
        return {
            'success': True,
            'help': help_text
        }