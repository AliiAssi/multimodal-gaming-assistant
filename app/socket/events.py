from flask import request
from app import socketio
from app.socket.manager import start_session, add_message, cleanup_session, set_voice_name, set_analyzer_index

@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    print(f"Client connected: {request.sid}")

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    print(f"Client disconnected: {request.sid}")
    cleanup_session(request.sid)

@socketio.on('setup')
def handle_setup(data):
    """Handle initial setup from client."""
    print(f"Received setup from client {request.sid}")
    start_session(request.sid)

@socketio.on('message')
def handle_message(data):
    """Handle client message."""
    success = add_message(request.sid, data)
    if not success:
        print(f"No active session for client {request.sid}")
        # Optionally, inform the client their session is not active
        socketio.emit('error', {'message': 'No active session'}, room=request.sid)
        
@socketio.on('voice_name')
def handle_voice_name(data):
    """Handle voice name change."""
    print(f"Received voice name change from client {request.sid}: {data}")
    voice_name_index = data.get('voice_name_index')
    
    success = set_voice_name(request.sid, voice_name_index)
    if not success:
        print(f"No active session for client {request.sid}")
        socketio.emit('error', {'message': 'No active session'}, room=request.sid)

@socketio.on('analyzer_index')
def handle_analyzer_index(data):
    """Handle analyzer index change."""
    print(f"Received analyzer index change from client {request.sid}: {data}")
    analyzer_index = data.get('analyzer_index')
    
    success = set_analyzer_index(request.sid, analyzer_index)
    if not success:
        print(f"No active session for client {request.sid}")
        socketio.emit('error', {'message': 'No active session'}, room=request.sid)
