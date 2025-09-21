"""
Command processor for terminal operations
"""
import os
import sys
import subprocess
import platform
from typing import Dict, Any, List, Optional

class CommandProcessor:
    """Main command processor for the terminal"""
    
    def __init__(self):
        self.current_directory = os.getcwd()
        self.command_history = []
        
    def execute_command(self, command: str) -> Dict[str, Any]:
        """Execute a command and return results"""
        try:
            self.command_history.append(command)
            
            # Split command into parts
            parts = command.strip().split()
            if not parts:
                return {'output': '', 'error': False}
            
            cmd = parts[0].lower()
            args = parts[1:] if len(parts) > 1 else []
            
            # Handle built-in commands
            if cmd == 'cd':
                return self._handle_cd(args)
            elif cmd == 'pwd':
                return {'output': self.current_directory, 'error': False}
            elif cmd == 'ls':
                return self._handle_ls(args)
            elif cmd == 'help':
                return self._handle_help()
            elif cmd == 'exit':
                return {'output': 'Goodbye!', 'error': False, 'exit': True}
            else:
                # Try to execute as system command
                return self._execute_system_command(command)
                
        except Exception as e:
            return {'output': f'Error: {str(e)}', 'error': True}
    
    def _handle_cd(self, args: List[str]) -> Dict[str, Any]:
        """Handle directory change command"""
        try:
            if not args:
                target = os.path.expanduser('~')
            else:
                target = args[0]
                
            if not os.path.isabs(target):
                target = os.path.join(self.current_directory, target)
                
            target = os.path.abspath(target)
            
            if os.path.exists(target) and os.path.isdir(target):
                self.current_directory = target
                os.chdir(target)
                return {'output': f'Changed directory to: {target}', 'error': False}
            else:
                return {'output': f'Directory not found: {target}', 'error': True}
                
        except Exception as e:
            return {'output': f'Error changing directory: {str(e)}', 'error': True}
    
    def _handle_ls(self, args: List[str]) -> Dict[str, Any]:
        """Handle list directory command"""
        try:
            target_dir = self.current_directory
            show_all = '-a' in args or '-la' in args
            show_long = '-l' in args or '-la' in args
            
            # Get directory contents
            items = os.listdir(target_dir)
            
            if not show_all:
                items = [item for item in items if not item.startswith('.')]
                
            items.sort()
            
            if show_long:
                output_lines = []
                for item in items:
                    path = os.path.join(target_dir, item)
                    try:
                        stat = os.stat(path)
                        size = stat.st_size
                        is_dir = os.path.isdir(path)
                        permissions = 'drwxr-xr-x' if is_dir else '-rw-r--r--'
                        output_lines.append(f'{permissions} {size:>8} {item}')
                    except:
                        output_lines.append(f'?????????? {item}')
                return {'output': '\n'.join(output_lines), 'error': False}
            else:
                return {'output': '  '.join(items), 'error': False}
                
        except Exception as e:
            return {'output': f'Error listing directory: {str(e)}', 'error': True}
    
    def _handle_help(self) -> Dict[str, Any]:
        """Show help information"""
        help_text = """Available Commands:
        
File Operations:
  ls [-l] [-a]     - List directory contents
  cd <dir>         - Change directory
  pwd              - Print working directory
  
System:
  help             - Show this help
  exit             - Exit terminal
  
Note: This is a simplified terminal. Full functionality available in web version."""
        
        return {'output': help_text, 'error': False}
    
    def _execute_system_command(self, command: str) -> Dict[str, Any]:
        """Execute system command"""
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                cwd=self.current_directory,
                capture_output=True, 
                text=True, 
                timeout=30
            )
            
            output = result.stdout
            if result.stderr:
                output += f"\nError: {result.stderr}"
                
            return {
                'output': output.strip() if output else 'Command executed successfully',
                'error': result.returncode != 0
            }
            
        except subprocess.TimeoutExpired:
            return {'output': 'Command timed out (30s limit)', 'error': True}
        except Exception as e:
            return {'output': f'Error executing command: {str(e)}', 'error': True}