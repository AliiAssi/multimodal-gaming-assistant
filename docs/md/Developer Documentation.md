# AI Gaming Assistant - Developer Documentation

## 📋 Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Setup Instructions](#setup-instructions)
4. [Code Structure](#code-structure)
5. [Core Components](#core-components)
6. [WebSocket Events](#websocket-events)
7. [AI Integration](#ai-integration)
8. [Game Analyzers](#game-analyzers)
9. [Session Management](#session-management)
10. [Configuration](#configuration)
11. [Deployment](#deployment)
12. [Troubleshooting](#troubleshooting)

## 🎯 Overview

The AI Gaming Assistant is a real-time multimodal gaming assistant that provides intelligent gameplay guidance using Google's Gemini 2.0 Flash API. The system processes live audio and video streams from games to deliver contextual coaching and strategic advice.

### Key Features
- **Real-time Multimodal Analysis**: Processes both audio and video streams simultaneously
- **Game-Specific Analyzers**: Modular analyzer system supporting Chess and Sports games
- **Live Audio Coaching**: AI-generated voice responses with multiple voice options
- **Dynamic Voice/Analyzer Switching**: Change voice or game analyzer during active sessions
- **Periodic Screen Analysis**: Automated analysis of gameplay screenshots
- **Session Persistence**: Maintains conversation context throughout gaming sessions

### Technology Stack
- **Backend**: Flask with Socket.IO for real-time communication
- **AI Engine**: Google Gemini 2.0 Flash API with live connect capabilities
- **Real-time Communication**: WebSockets via Socket.IO
- **Async Processing**: AsyncIO for concurrent task management
- **Session Management**: Thread-based session isolation

## 🏗️ System Architecture

```mermaid
graph TB
    A[Game Client] -->|WebSocket| B[Flask + Socket.IO]
    B -->|Audio/Video Stream| C[ClientSession]
    C -->|Live Connect| D[Gemini 2.0 Flash API]
    D -->|AI Response| C
    C -->|Audio Output| B
    B -->|Real-time Response| A
    
    C --> E[Game Analyzer]
    E --> F[ChessAnalyzer]
    E --> G[SportsAnalyzer]
    
    C --> H[Stream Tasks]
    H --> I[Send Task]
    H --> J[Receive Task]
    H --> K[Analysis Task]
    
    B --> L[Session Manager]
    L --> M[Thread Pool]
```

### Core Architecture Principles

1. **Session Isolation**: Each client runs in its own thread with dedicated event loop
2. **Modular Analyzers**: Game-specific analysis modules that can be swapped dynamically
3. **Async Task Management**: Concurrent handling of audio/video streams and analysis
4. **Real-time Processing**: Low-latency communication between client and AI

## 📦 Setup Instructions

### Prerequisites
- Python 3.9+
- Google Cloud Platform account with Gemini API access
- Modern web browser with WebRTC support

### Installation

1. **Clone and Setup Environment**
```bash
git clone <repository-url>
cd ai-gaming-assistant
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure Environment Variables**
Create `.env` file in the project root:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key
MODEL=gemini-2.0-flash-exp
SUGGESTION_INTERVAL=...
```

3. **Run Development Server**
```bash
python run.py
```

Access the application at `http://localhost:5000`

## 🔍 Code Structure

```
app/
├── __init__.py                 # Flask app factory with Socket.IO
├── config.py                  # Configuration management
├── analysis/                  # Game-specific analyzers
│   ├── __init__.py
│   ├── chess.py              # Chess game analyzer
│   └── sports.py             # Sports game analyzer
├── gemini/                   # Gemini AI integration
│   ├── __init__.py
│   ├── client.py             # Gemini client setup
│   ├── session.py            # ClientSession management
│   ├── prompts.py            # AI prompts for different games
│   ├── gemini_config.py      # Voice and API configuration
│   ├── stream_tasks.py       # Async streaming tasks
│   ├── session_cleanup.py    # Session cleanup utilities
│   └── available_analyzers.py # Analyzer registry
├── routes/
│   ├── __init__.py
│   └── main.py               # HTTP route handlers
├── socket/                   # WebSocket event handling
│   ├── __init__.py
│   ├── events.py             # Socket.IO event handlers
│   └── manager.py            # Session management
├── static/                   # Frontend assets
└── templates/                # HTML templates
    └── index.html            # Main application interface
```

## 🔧 Core Components

### ClientSession (`app/gemini/session.py`)

The `ClientSession` class is the heart of the system, managing individual client connections and their AI sessions.

```python
class ClientSession:
    def __init__(self, sid: str):
        self.sid = sid                          # Socket.IO session ID
        self.message_queue = Queue()            # Message queue for Gemini
        self.gemini_session = None              # Active Gemini session
        self.active = True                      # Session status
        self.analyzer = ChessAnalyzer(self)     # Default analyzer
        self.voice_name_index = 0               # Voice selection
        self.analyzer_index = 0                 # Analyzer selection
        self.is_greeting_sent = False           # Greeting state
```

**Key Methods:**
- `start_gemini_session()`: Establishes connection to Gemini API
- `set_analyzer(index)`: Dynamically switches game analyzers
- `set_voice_name(index)`: Changes AI voice during session
- `add_message(message)`: Queues messages for processing

### Stream Tasks (`app/gemini/stream_tasks.py`)

Handles bidirectional communication with Gemini API:

```python
async def send_to_gemini(session):
    """Processes message queue and sends to Gemini API"""
    # Handles audio/pcm and image/jpeg data
    # Stores last screen image for analysis
    
async def receive_from_gemini(session):
    """Receives AI responses and forwards to client"""
    # Processes text and audio responses
    # Emits real-time responses via Socket.IO
```

### Session Manager (`app/socket/manager.py`)

Thread-based session management:

```python
def start_session(sid):
    """Creates new thread with dedicated event loop for client"""
    
def run_client_session(sid):
    """Runs ClientSession in isolated event loop"""
    
def cleanup_session(sid):
    """Gracefully terminates session and cleans up resources"""
```

## 🔌 WebSocket Events

### Client → Server Events

#### `connect`
**Description**: Establishes WebSocket connection
**Handler**: `handle_connect()` in `events.py`

#### `setup`
**Description**: Initializes new gaming session
**Handler**: `handle_setup(data)`
**Triggers**: Creates new `ClientSession` and starts Gemini connection

#### `message`
**Description**: Sends audio/video data to AI
**Data Format**:
```javascript
{
  "realtime_input": {
    "media_chunks": [
      {
        "data": base64_encoded_data,
        "mime_type": "audio/pcm" | "image/jpeg"
      }
    ]
  }
}
```

#### `voice_name`
**Description**: Changes AI voice
**Data**: `{"voice_name_index": 0-7}`
**Handler**: `handle_voice_name(data)`

#### `analyzer_index`
**Description**: Switches game analyzer
**Data**: `{"analyzer_index": 0-1}`
**Handler**: `handle_analyzer_index(data)`

### Server → Client Events

#### `message`
**Description**: AI response delivery
**Data Formats**:
```javascript
{"text": "AI coaching text"}           // Text response
{"audio": "base64_encoded_audio"}     // Audio response
```

#### `status`
**Description**: System status updates
**Data**: `{"status": "Changing voice..."}`

#### `error`
**Description**: Error notifications
**Data**: `{"message": "Error description"}`

## 🧠 AI Integration

### Gemini API Configuration

The system uses Google's Gemini 2.0 Flash with live connect capabilities:

```python
# app/gemini/client.py
client = genai.Client(
    http_options={'api_version': 'v1alpha'}
)

# Live connect configuration
def get_live_connect_config(voice_name_index):
    return types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=speech_config(voice_name_index),
        context_window_compression=context_window_compression,
    )
```

### Voice Configuration

8 different AI voices available:

```python
voice_name_map = {
    0: "Puck",    1: "Charon",  2: "Kore",    3: "Fenrir",
    4: "Aoede",   5: "Leda",    6: "Orus",    7: "Zephyr"
}
```

### Context Window Compression

Implements sliding window compression for extended conversations:

```python
context_window_compression = types.ContextWindowCompressionConfig(
    sliding_window=types.SlidingWindow(),
)
```

## 🎮 Game Analyzers

### Chess Analyzer (`app/analysis/chess.py`)

**Features:**
- **FEN Extraction**: Uses Gemini vision to extract board position
- **Periodic Analysis**: Analyzes screen every `SUGGESTION_INTERVAL` seconds
- **Dual Mode Coaching**: Coach mode (guidance) vs Player mode (direct moves)

**Key Methods:**
```python
async def extract_fen_from_image_via_gemini(session, base64_image):
    """Extracts chess position in FEN notation from screenshot"""
    
async def send_periodic_analysis(self):
    """Main analysis loop - sends greeting and periodic analysis"""
```

**Analysis Flow:**
1. Send greeting prompt on first interaction
2. Extract FEN from current screen image
3. Send analysis prompt with board position
4. Provide contextual coaching advice

### Sports Analyzer (`app/analysis/sports.py`)

**Features:**
- **Game Context Analysis**: Analyzes sports gameplay situations
- **Tactical Coaching**: Provides strategic advice for sports games
- **Simplified Analysis**: Focuses on game state without position extraction

**Key Methods:**
```python
async def send_periodic_analysis(self):
    """Analyzes sports gameplay and provides tactical advice"""
```

### Analyzer Registry

```python
# app/gemini/available_analyzers.py
AVAILABLE_ANALYZERS = [
    ChessAnalyzer,    # Index 0
    SportsAnalyzer,   # Index 1
    None              # Placeholder for future analyzers
]
```

## 🔄 Session Management

### Session Lifecycle

1. **Connection**: Client connects via WebSocket
2. **Setup**: `setup` event triggers session creation
3. **Thread Creation**: New thread with isolated event loop
4. **Gemini Connection**: Live connect session established
5. **Task Group**: Three concurrent tasks started:
   - Send task (client → Gemini)
   - Receive task (Gemini → client)
   - Analysis task (periodic screen analysis)
6. **Dynamic Updates**: Voice/analyzer can be changed during session
7. **Cleanup**: Graceful shutdown of all tasks and resources

### Session Restart Logic

When voice or analyzer changes:
1. Mark session inactive
2. Cancel main task
3. Clean up all resources
4. Create new analyzer instance
5. Restart session with new settings
6. Resume normal operation

### Resource Management

- **Thread Isolation**: Each client gets dedicated thread
- **Event Loop**: Separate asyncio loop per session
- **Task Cancellation**: Proper cleanup of async tasks
- **Memory Management**: Images stored temporarily, cleared after analysis

## ⚙️ Configuration

### Environment Variables

```python
# app/config.py
class Config:
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    MODEL = os.getenv('MODEL', 'gemini-2.0-flash-exp')
    SUGGESTION_INTERVAL = int(os.getenv('SUGGESTION_INTERVAL', 30))
    SECRET_KEY = os.getenv('SECRET_KEY')
    HOST = os.getenv('HOST', 'localhost')
    PORT = int(os.getenv('PORT', 5000))
```

### Default Settings

- **Analysis Interval**: 30 seconds between screen analyses
- **Default Voice**: Puck (index 0)
- **Default Analyzer**: Chess (index 0)
- **Response Modality**: Audio only

## 🚀 Deployment

### Development Deployment

```bash
python run.py
# Runs on http://localhost:5000
```

### Production Considerations

1. **Environment Variables**: Set production API keys and secrets
2. **HTTPS/WSS**: Use secure connections for WebSocket communication
3. **Process Management**: Use process manager like PM2 or systemd
4. **Resource Limits**: Monitor memory usage for concurrent sessions
5. **Error Handling**: Implement proper logging and error recovery

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5001

CMD ["python", "run.py"]

```

## 🔧 Troubleshooting

### Common Issues

#### Session Not Starting
**Symptoms**: Client connects but no AI responses
**Solutions**:
- Verify `GOOGLE_API_KEY` is set correctly
- Check Gemini API quota and billing
- Ensure `setup` event is sent after connection

#### Voice/Analyzer Changes Not Working
**Symptoms**: Settings change but behavior doesn't update
**Solutions**:
- Check that session restart completes successfully
- Verify analyzer index is within valid range (0-1)
- Monitor logs for session restart errors

#### Memory Leaks
**Symptoms**: Increasing memory usage over time
**Solutions**:
- Ensure sessions are properly cleaned up on disconnect
- Check that image data is not accumulating
- Monitor thread creation and cleanup

#### Audio Processing Issues
**Symptoms**: No audio responses or poor quality
**Solutions**:
- Verify WebRTC is properly capturing audio
- Check audio format is PCM as expected
- Ensure proper base64 encoding of audio data

### Debug Logging

Add logging to troubleshoot issues:

```python
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add to critical functions:
logger.info(f"Session starting for {sid}")
logger.error(f"Error in analysis: {e}")
```

### Performance Monitoring

- **Active Sessions**: Monitor `client_sessions` dictionary size
- **Memory Usage**: Track memory consumption per session
- **Response Latency**: Measure time from message to response
- **Error Rates**: Monitor exception frequency in logs

## 📚 Development Guidelines

### Adding New Analyzers

1. Create new analyzer class in `app/analysis/`
2. Implement required methods: `__init__`, `send_periodic_analysis`
3. Add to `AVAILABLE_ANALYZERS` list
4. Create appropriate prompts in `prompts.py`

### Extending Prompt System

- Follow single-sentence response format
- Include safety checks for game state validation
- Implement coaching vs direct advice routing
- Test prompt effectiveness with actual gameplay

### Testing Strategy

1. **Integration Tests**: Test WebSocket communication flow
2. **Load Tests**: Test concurrent session handling
3. **Manual Tests**: Test with actual game scenarios

---

**Last Updated**: May 31, 2025  
**Version**: 1.0.0  
**Technology**: Flask + Socket.IO + Gemini 2.0 Flash  
