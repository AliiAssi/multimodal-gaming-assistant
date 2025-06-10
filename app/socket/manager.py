import json
import threading
import time
import asyncio

from app.gemini.session import ClientSession

# to store client sessions
client_sessions = {}

def get_client_session(sid):
    """Get a client session by socket ID."""
    return client_sessions.get(sid)

def run_client_session(sid):
    """Runs a client session in its own event loop."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    session = ClientSession(sid)
    client_sessions[sid] = session
    session.event_loop = loop
    
    try:
        loop.run_until_complete(session.start_gemini_session())
    except Exception as e:
        print(f"Error running client session: {e}")
    finally:
        loop.close()
        if sid in client_sessions:
            del client_sessions[sid]

def start_session(sid):
    """Start a new client session in a separate thread."""
    thread = threading.Thread(
        target=run_client_session,
        args=(sid, )
    )
    thread.daemon = True
    thread.start()
    
def add_message(sid, message):
    """Add a message to the client's session."""
    if sid in client_sessions:
        client_sessions[sid].add_message(json.dumps(message))
        return True
    else:
        print(f"No active session for client {sid}")
        return False

def set_voice_name(sid, voice_name_index):
    """Set the voice name for a client session."""
    if sid in client_sessions:
        client_sessions[sid].set_voice_name(voice_name_index)
        return True
    else:
        print(f"No active session for client {sid}")
        return False

def set_analyzer_index(sid, analyzer_index):
    """Set the analyzer index for a client session."""
    if sid in client_sessions:
        client_sessions[sid].set_analyzer(analyzer_index)
        return True
    else:
        print(f"No active session for client {sid}")
        return False
    
def cleanup_session(sid):
    """Clean up a client session."""
    if sid in client_sessions:
        session = client_sessions[sid]
        # Mark as inactive first to prevent new operations
        session.active = False
        
        # Schedule cleanup in the session's event loop
        if session.event_loop:
            try:
                future = asyncio.run_coroutine_threadsafe(session.cleanup(), session.event_loop)
                # Wait for a short time for the cleanup to complete
                future.result(timeout=1.0)
            except (concurrent.futures.TimeoutError, RuntimeError):
                print(f"Cleanup timed out or event loop closed for {sid}")
                
        # Remove from dict after a short delay to allow cleanup to complete
        def delayed_remove():
            time.sleep(0.5)
            if sid in client_sessions:
                del client_sessions[sid]
                
        # Run the delayed removal in a separate thread to not block
        threading.Thread(target=delayed_remove).start()
        return True
    return False