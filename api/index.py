"""
Vercel serverless function for Python Terminal API
"""
from http.server import BaseHTTPRequestHandler
import json
import os
import sys
import urllib.parse

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import with error handling
try:
    from api.terminal import ServerlessTerminal
except ImportError as e:
    print(f"Import error: {e}")
    # Fallback - create a simple terminal
    class ServerlessTerminal:
        def execute_command(self, command, session_data=None):
            return {
                'success': True,
                'output': f'Echo: {command}',
                'error': False,
                'current_directory': '/tmp',
                'session_data': session_data or {}
            }
        def get_completions(self, partial_command):
            return {'completions': ['ls', 'cd', 'pwd', 'echo']}
        def get_ai_suggestions(self, query):
            return {'suggestions': []}
        def get_help(self, command=None):
            return {'help': 'Terminal help - basic commands: ls, cd, pwd, echo'}

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        """Handle GET requests"""
        try:
            if self.path == '/api/health':
                self._send_json({
                    'status': 'ok',
                    'message': 'Python Terminal API is running on Vercel!',
                    'version': '1.0.0',
                    'environment': 'serverless'
                })
                return
            
            # Handle help endpoint
            elif self.path.startswith('/api/help'):
                query = urllib.parse.urlparse(self.path).query
                params = urllib.parse.parse_qs(query)
                command = params.get('command', [None])[0]
                
                terminal = ServerlessTerminal()
                result = terminal.get_help(command)
                self._send_json(result)
                return
            
            else:
                self._send_error(404, 'Endpoint not found')
                
        except Exception as e:
            self._send_error(500, f'Server error: {str(e)}')
    
    def do_POST(self):
        """Handle POST requests"""
        try:
            # Read request body
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length:
                body = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(body) if body else {}
            else:
                data = {}
            
            # Route to appropriate handler
            if self.path == '/api/execute':
                self._handle_execute(data)
            elif self.path == '/api/complete':
                self._handle_complete(data)
            elif self.path == '/api/ai-suggestions':
                self._handle_ai_suggestions(data)
            else:
                self._send_error(404, 'Endpoint not found')
                
        except Exception as e:
            self._send_error(500, f'Server error: {str(e)}')
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()
    
    def _handle_execute(self, data):
        """Handle command execution"""
        try:
            command = data.get('command', '').strip()
            session_data = data.get('session_data', {})
            
            if not command:
                result = {
                    'success': True,
                    'command': '',
                    'output': '',
                    'error': False,
                    'current_directory': session_data.get('current_directory', '/tmp'),
                    'session_data': session_data
                }
            else:
                terminal = ServerlessTerminal()
                result = terminal.execute_command(command, session_data)
            
            self._send_json(result)
        except Exception as e:
            self._send_error(500, f'Execution error: {str(e)}')
    
    def _handle_complete(self, data):
        """Handle command completion"""
        try:
            partial_command = data.get('command', '')
            
            terminal = ServerlessTerminal()
            result = terminal.get_completions(partial_command)
            
            self._send_json(result)
        except Exception as e:
            self._send_error(500, f'Completion error: {str(e)}')
    
    def _handle_ai_suggestions(self, data):
        """Handle AI suggestions"""
        try:
            query = data.get('query', '')
            
            terminal = ServerlessTerminal()
            result = terminal.get_ai_suggestions(query)
            
            self._send_json(result)
        except Exception as e:
            self._send_error(500, f'AI suggestions error: {str(e)}')
    
    def _send_json(self, data):
        """Send JSON response with CORS headers"""
        response = json.dumps(data)
        self.send_response(200)
        self._send_cors_headers()
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        self.wfile.write(response.encode())
    
    def _send_error(self, code, message):
        """Send error response with CORS headers"""
        response = json.dumps({'error': message, 'success': False})
        self.send_response(code)
        self._send_cors_headers()
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        self.wfile.write(response.encode())
    
    def _send_cors_headers(self):
        """Send CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')