# AI Gaming Assistant

**Real-time Multimodal Gaming Assistant powered by Google Gemini 2.0 Flash**

A cutting-edge AI-powered gaming assistant that provides intelligent gameplay guidance through live audio and video stream analysis. Built with Flask, Socket.IO, and Google's Gemini 2.0 Flash API, this system delivers contextual coaching and strategic advice across multiple gaming genres with ultra-low latency.

[![Python](https://img.shields.io/badge/python-3.9+-green.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/flask-latest-red.svg)](https://flask.palletsprojects.com)
---

## 🌟 Key Features

### 🎯 **Real-time Multimodal Analysis**
- Simultaneous processing of audio and video streams
- Live screen capture analysis for game state understanding
- Contextual AI responses based on visual gameplay elements

### 🎮 **Game-Specific Intelligence**
- **Chess Analyzer**: Advanced position evaluation, tactical pattern recognition, and hybrid coaching/player modes
- **Sports Analyzer**: Real-time strategic advice for sports games
- **Modular Architecture**: Easily extensible for FPS, MOBA, RPG, and other genres

### 🗣️ **Dynamic Voice Interaction**
- 8 distinct AI voice personalities (Puck, Charon, Kore, Fenrir, Aoede, Leda, Orus, Zephyr)
- Real-time voice switching during active sessions
- Context-aware tone adaptation (coaching vs competitive modes)

### ⚡ **Performance Optimized**
- Average 150ms end-to-end response latency
- Support for 50+ concurrent gaming sessions
- Thread-based session isolation for scalability
- Efficient WebSocket communication pipeline

---

## 🏗️ System Architecture

The system follows a sophisticated modular architecture designed for high-performance real-time gaming scenarios:

### Core Architecture Principles
1. **Session Isolation**: Each client runs in dedicated thread with event loop
2. **Modular Analyzers**: Game-specific analysis modules with dynamic switching
3. **Async Task Management**: Concurrent handling of audio/video streams
4. **Real-time Processing**: Optimized for competitive gaming latency requirements

### Communication Pipeline
```
Client (Game Stream) → WebRTC → Flask Backend → Gemini 2.0 Flash API → Socket.IO → Client (AI Response)
```

---

## 📁 Project Structure


```
app/
├── __init__.py              # Flask app factory
├── config.py               # Configuration management
├── analysis/               # Game-specific analysis modules
│   ├── chess.py           # Chess game analysis
│   ├── sports.py          # Sports game analysis
│   └── __init__.py
├── gemini/                # Gemini AI integration
│   ├── client.py          # Gemini API client
│   ├── session.py         # AI session management
│   ├── prompts.py         # Prompt templates
│   ├── gemini_config.py   # AI configuration
│   ├── stream_tasks.py    # Streaming task management
│   ├── session_cleanup.py # Session cleanup utilities
│   └── available_analyzers.py # Available analysis modules
├── routes/                # HTTP route handlers
│   ├── main.py           # Main application routes
│   └── __init__.py
├── socket/               # WebSocket event handlers
│   ├── events.py         # Socket.IO event definitions
│   ├── manager.py        # Socket connection management
│   └── __init__.py
├── static/              # Frontend assets
│   ├── css/            # Stylesheets
│   └── js/             # JavaScript modules
└── templates/          # Jinja2 templates
    ├── index.html      # Main application template
    └── components/     # Reusable template components
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Google Cloud Platform account with Gemini API access
- Modern web browser with WebRTC support

### 1. Clone & Setup Environment

```bash
git clone https://github.com/larawehbe/ai-gaming.git
cd ai-gaming
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key
MODEL=gemini-2.0-flash-exp
SUGGESTION_INTERVAL=30
```

### 3. Launch the Application

```bash
python run.py
```

Navigate to `http://localhost:5000` to start your AI gaming session.

---

## 🎮 Game-Specific Features

### Chess Assistant
- **Hybrid Role Architecture**: Intelligent routing between COACH (default) and PLAYER modes
- **FEN Position Extraction**: Computer vision-based board state analysis
- **Knowledge Base Integration**: Enhanced with Chess.com strategic principles
- **Safety Verification**: Piece movement validation to prevent illegal suggestions
- **Educational Focus**: Develops player skills through guided thinking

### Sports Analyzer
- **Game Context Analysis**: Real-time situation assessment
- **Tactical Coaching**: Strategic advice for sports gameplay
- **Fast-Paced Optimization**: Streamlined analysis for quick decision-making

---

## 🔧 Advanced Configuration

### WebSocket Events

#### Client → Server
| Event | Purpose | Description |
|-------|---------|-------------|
| `connect` | Connection | Establishes WebSocket connection |
| `setup` | Initialization | Initializes new gaming session |
| `message` | Data Stream | Sends audio/video data to AI |
| `voice_name` | Voice Control | Changes AI voice dynamically |
| `analyzer_index` | Analyzer Switch | Switches game analyzer |

#### Server → Client
| Event | Purpose | Description |
|-------|---------|-------------|
| `message` | AI Response | Delivers AI coaching responses |
| `status` | System Status | Provides system status updates |
| `error` | Error Handling | Sends error notifications |

### Available AI Voices
```python
VOICES = [
    "Puck",     # Playful and energetic
    "Charon",   # Deep and authoritative  
    "Kore",     # Calm and analytical
    "Fenrir",   # Intense and focused
    "Aoede",    # Musical and encouraging
    "Leda",     # Gentle and supportive
    "Orus",     # Wise and strategic
    "Zephyr"    # Light and quick
]
```

---

## 🚀 Deployment

### Development
```bash
python run.py
# Runs on http://localhost:5000
```

### Production Checklist
- ✅ Set production API keys and secrets
- ✅ Configure HTTPS/WSS for secure WebSocket communication
- ✅ Implement process management (PM2/systemd)
- ✅ Monitor resource usage for concurrent sessions
- ✅ Set up logging and error recovery
- ✅ Configure load balancing for horizontal scaling

### Docker Deployment
```bash
docker build -t ai-gaming-assistant .
docker run -p 5000:5000 --env-file .env ai-gaming-assistant
```

---

## 🧪 Testing & Performance

### Performance Metrics
- **Concurrent Users**: Successfully tested with 50+ simultaneous sessions
- **Response Latency**: Average 150ms end-to-end response time
- **Cross-Genre Consistency**: Maintained coherent persona across game types
- **Memory Efficiency**: Optimized session cleanup prevents memory leaks

### Testing Strategy
- **Integration Tests**: WebSocket communication flow validation
- **Load Tests**: Concurrent session handling capacity
- **Manual Tests**: Real-world gaming scenario validation
- **Performance Tests**: Response latency and resource monitoring

---

## 🛠️ Development Guidelines

### Adding New Game Analyzers

1. Create analyzer class in `app/analysis/`:
```python
class NewGameAnalyzer:
    def __init__(self, session):
        self.session = session
    
    def send_periodic_analysis(self, image_data):
        # Implement game-specific analysis
        pass
```

2. Add to `AVAILABLE_ANALYZERS` in `available_analyzers.py`
3. Create prompts in `prompts.py`
4. Test with real gameplay scenarios

### Prompt Engineering Best Practices
- **Concise Responses**: Single-sentence format for rapid comprehension
- **Context Integration**: Leverage game state awareness
- **Educational Value**: Prioritize learning over direct answers
- **Reliability Testing**: Extensive validation across scenarios

---

## 🔍 Troubleshooting

### Common Issues

**Session Not Starting**
- Verify `GOOGLE_API_KEY` is correctly set
- Check Gemini API quota and billing status
- Ensure `setup` event is sent after WebSocket connection

**High Memory Usage**
- Confirm sessions are properly cleaned up on disconnect
- Monitor image data accumulation
- Check thread creation and cleanup processes

**Audio/Video Sync Issues**
- Verify WebRTC compatibility in browser
- Check network stability and bandwidth
- Monitor timestamp correlation system

---

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details on:
- Code style and standards
- Testing requirements
- Pull request process
- Issue reporting

---

## 📊 Technical Innovations

### Prompt Engineering Framework
Advanced prompt optimization with focus on reliability and educational value through extensive iterative testing and coaching-first methodologies.

### Multimodal Data Synchronization
Sophisticated timestamp-based correlation system ensuring temporal alignment of audio and video inputs for accurate analysis.

### Static Persona Modulation
Personality Selection system that adjusts coaching style based on gameplay scenarios and user skill level.

---

## 🔮 Future Roadmap

### Immediate Enhancements
- Redis integration for distributed session management
- Additional gaming genres (RTS, Racing, Puzzle games)
- Enhanced natural language query processing

### Long-term Vision
- Machine learning pipeline for personalized gaming advice
- Streaming platform integration (Twitch, YouTube Gaming)
- Multi-language support for global gaming communities
- Advanced analytics dashboard for gameplay improvement tracking

---

## 👨‍💻 Developer

**Ali Assi**  
*Data scientist and Web Developer*

- **Repository**: [GitHub](https://github.com/AliiAssi/)

---

## 🙏 Acknowledgments

- Google Gemini team for the powerful 2.0 Flash API
- Chess.com for educational content integration
- Open source community for Flask and Socket.IO frameworks
- Beta testers and gaming community feedback

---

<div align="center">

**Ready to elevate your gaming experience?**  
[Get Started](https://github.com/larawehbe/ai-gaming)

*Built with ❤️ for gamers, by gamers*

</div>