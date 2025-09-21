from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from terminal.core.processor import CommandProcessor

app = Flask(__name__)
app.config['SECRET_KEY'] = 'python_terminal_secret_key'
CORS(app, origins="*")
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize command processor
command_processor = CommandProcessor()

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'data': 'Connected to Python Terminal'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('command')
def handle_command(data):
    command = data.get('command', '').strip()
    
    if not command:
        emit('response', {'output': '', 'error': False})
        return
    
    try:
        result = command_processor.process_command(command)
        emit('response', {
            'output': result,
            'error': False,
            'cwd': command_processor.current_directory
        })
    except Exception as e:
        emit('response', {
            'output': f'Error: {str(e)}',
            'error': True,
            'cwd': command_processor.current_directory
        })

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)