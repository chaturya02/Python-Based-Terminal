"""
Main CLI entry point for Python Terminal
"""
import sys
import os
from pathlib import Path

# Add the current directory to the Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def main():
    """Main entry point for the CLI terminal"""
    try:
        from terminal.cli import TerminalCLI
        
        # Initialize and run the terminal
        terminal = TerminalCLI()
        
        # Handle command line arguments
        if len(sys.argv) > 1:
            if sys.argv[1] == '-c' and len(sys.argv) > 2:
                # Execute single command
                command = ' '.join(sys.argv[2:])
                terminal.execute_single_command(command)
            elif sys.argv[1] == '-f' and len(sys.argv) > 2:
                # Execute commands from file
                terminal.execute_from_file(sys.argv[2])
            else:
                print("Usage: python main.py [-c 'command'] [-f filename]")
                sys.exit(1)
        else:
            # Interactive mode
            terminal.run()
            
    except ImportError as e:
        print(f"Error: Could not import terminal module: {e}")
        print("Please make sure all dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nGoodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()