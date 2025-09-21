"""
CLI interface for the terminal
"""
import sys
import os
from typing import Optional
from .core.processor import CommandProcessor

class TerminalCLI:
    """Command Line Interface for the terminal"""
    
    def __init__(self):
        self.processor = CommandProcessor()
        self.running = True
        
    def run(self):
        """Run the interactive terminal"""
        print("🖥️ Python Terminal - CLI Mode")
        print("Type 'help' for available commands, 'exit' to quit")
        print("-" * 50)
        
        while self.running:
            try:
                # Get current directory name for prompt
                current_dir = os.path.basename(self.processor.current_directory)
                if not current_dir:
                    current_dir = self.processor.current_directory
                
                # Show prompt and get input
                prompt = f"user@terminal:{current_dir}$ "
                command = input(prompt).strip()
                
                if not command:
                    continue
                    
                # Execute command
                result = self.processor.execute_command(command)
                
                # Display output
                if result.get('output'):
                    print(result['output'])
                    
                # Check for exit
                if result.get('exit'):
                    self.running = False
                    
            except KeyboardInterrupt:
                print("\nUse 'exit' to quit gracefully.")
                continue
            except EOFError:
                print("\nGoodbye!")
                break
                
        print("Terminal session ended.")
    
    def execute_single_command(self, command: str):
        """Execute a single command and exit"""
        result = self.processor.execute_command(command)
        
        if result.get('output'):
            print(result['output'])
            
        # Exit with error code if command failed
        if result.get('error'):
            sys.exit(1)
    
    def execute_from_file(self, filename: str):
        """Execute commands from a file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                commands = f.readlines()
                
            for i, command in enumerate(commands, 1):
                command = command.strip()
                if not command or command.startswith('#'):
                    continue
                    
                print(f"[{i}] {command}")
                result = self.processor.execute_command(command)
                
                if result.get('output'):
                    print(result['output'])
                    
                if result.get('error'):
                    print(f"Command failed at line {i}")
                    sys.exit(1)
                    
                if result.get('exit'):
                    break
                    
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found")
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}")
            sys.exit(1)