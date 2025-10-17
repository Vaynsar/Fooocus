# VAYNSAR - Advanced AI Assistant

<div align="center">

![VAYNSAR Logo](docs/images/vaynsar-logo.png)

**V**oice **A**ctivated **Y**et **N**atural **S**mart **A**ssistant **R**obot

*A JARVIS-like AI assistant with voice interaction, holographic UI, and comprehensive control systems*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

</div>

## 🚀 Overview

VAYNSAR is an advanced AI assistant inspired by JARVIS from Iron Man, built with modern open-source technologies. It provides voice interaction, holographic 3D interfaces, smart home control, security monitoring, health tracking, workshop automation, and much more.

### ✨ Key Features

- 🗣️ **Voice Interaction**: Wake word detection ("VAYNSAR") with Whisper STT and Piper TTS
- 🧠 **Advanced NLP**: Local LLaMA 3 or Mistral models via Ollama
- 🌐 **Holographic UI**: React + Three.js 3D interface with JARVIS-like aesthetics
- 🏠 **Smart Home Control**: Home Assistant integration for device automation
- 🔒 **Security System**: Camera monitoring, threat detection, and lockdown protocols
- 🏥 **Health Monitoring**: Fitness tracking, health metrics, and wellness insights
- 🔧 **Workshop Automation**: 3D printing, CNC control, and robotic assistants (Dum-E, U, Butterfingers)
- 💰 **Financial Tracking**: Budget management, expense tracking, and investment monitoring
- 📚 **Research Assistant**: Information search, paper analysis, and knowledge management
- 🌐 **Real-time Communication**: WebSocket-based live updates and notifications

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│         Frontend (React + Three.js)    │
│  ┌─────────────┬─────────────────────┐  │
│  │ Holographic │   Dashboard UI      │  │
│  │ Interface   │   Voice Interface   │  │
│  └─────────────┴─────────────────────┘  │
└──────────────┬──────────────────────────┘
               │ WebSocket + REST API
┌──────────────▼──────────────────────────┐
│         Backend (FastAPI + Python)     │
│  ┌─────────────┬─────────────────────┐  │
│  │ NLP Engine  │   Action Executor   │  │
│  │ Voice STT   │   Module Manager    │  │
│  │ Voice TTS   │   WebSocket Hub     │  │
│  └─────────────┴─────────────────────┘  │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         Core Services                   │
│  ┌─────────────┬─────────────────────┐  │
│  │ PostgreSQL  │      Ollama         │  │
│  │ Database    │   (LLaMA/Mistral)   │  │
│  │ Redis Cache │   Home Assistant    │  │
│  └─────────────┴─────────────────────┘  │
└─────────────────────────────────────────┘
```

## 🛠️ Technology Stack

### Core Components
- **Backend**: Python 3.11+ with FastAPI
- **Frontend**: React 18 with TypeScript and Three.js
- **AI/ML**: Ollama (LLaMA 3/Mistral), OpenAI Whisper, Piper TTS
- **Database**: PostgreSQL 15 with Redis caching
- **Real-time**: WebSocket connections for live updates
- **Containerization**: Docker and Docker Compose

### AI & Voice
- **Speech Recognition**: OpenAI Whisper (offline) with wake word detection
- **Natural Language**: LLaMA 3 8B or Mistral 7B via Ollama (local)
- **Text-to-Speech**: Piper TTS with British accent voice model
- **Computer Vision**: OpenCV with YOLO for object detection

### Integration & Automation
- **Smart Home**: Home Assistant integration
- **Security**: Camera monitoring with motion detection
- **Workshop**: 3D printer (OctoPrint), CNC control, robotic systems
- **Health**: Fitness tracker APIs, manual metric logging
- **Finance**: Transaction tracking, budget management

## 📋 Prerequisites

### Hardware Requirements
- **CPU**: Intel i7/AMD Ryzen 7 or better (for AI processing)
- **RAM**: 16GB minimum, 32GB recommended (for LLM models)
- **GPU**: NVIDIA RTX 3060+ recommended (optional, for faster inference)
- **Storage**: 100GB+ available space (models and data)
- **Network**: Stable internet connection for initial setup

### Software Requirements
- **Operating System**: Linux (Ubuntu 22.04 LTS recommended), macOS, or Windows with WSL2
- **Docker**: Version 20.10+
- **Docker Compose**: Version 2.0+
- **Git**: For cloning the repository
- **Node.js**: Version 18+ (for frontend development)
- **Python**: Version 3.11+ (for backend development)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/suryansh/vaynsar.git
cd vaynsar
```

### 2. Environment Setup

Create environment configuration:

```bash
cp .env.example .env
```

Edit `.env` file with your settings:

```bash
# Core Settings
DEBUG=true
SECRET_KEY=your-secret-key-change-this-in-production

# Database
POSTGRES_URL=postgresql://suryansh:secure_password@localhost:5432/vaynsar
REDIS_URL=redis://localhost:6379

# AI Models
OLLAMA_HOST=http://localhost:11434
LLM_MODEL=llama3
WHISPER_MODEL=base
TTS_ENGINE=piper
TTS_VOICE=en_GB-alan-medium

# Voice Settings
WAKE_WORD=vaynsar
VOICE_CONFIDENCE_THRESHOLD=0.8

# External APIs (optional)
OPENAI_API_KEY=your-openai-key
HOMEASSISTANT_URL=http://localhost:8123
HOMEASSISTANT_TOKEN=your-ha-token
```

### 3. Docker Deployment (Recommended)

Start all services with Docker Compose:

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
docker-compose ps
```

### 4. Manual Installation (Development)

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install and start Ollama
curl https://ollama.ai/install.sh | sh
ollama serve &
ollama pull llama3

# Start backend server
python main.py
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

#### Database Setup

```bash
# Start PostgreSQL (if not using Docker)
sudo systemctl start postgresql

# Create database
sudo -u postgres createdb vaynsar

# Run migrations (schema is auto-created)
```

### 5. Access VAYNSAR

- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 🎮 Usage Guide

### Voice Interaction

1. **Wake Word Activation**: Say "VAYNSAR" to activate voice recognition
2. **Voice Commands**: Speak naturally after activation
3. **Keyboard Shortcut**: Press `Ctrl+V` to toggle voice listening
4. **Voice Interface**: Click the microphone icon in the top-right corner

### Example Voice Commands

```
"VAYNSAR, turn on the living room lights"
"VAYNSAR, what's the security status?"
"VAYNSAR, show me my health metrics"
"VAYNSAR, start a 3D print job"
"VAYNSAR, check the weather"
"VAYNSAR, add a task to my list"
"VAYNSAR, what's my net worth?"
```

### Web Interface Navigation

- **Dashboard**: Main overview of all systems
- **Security Panel**: Camera feeds, threat monitoring, lockdown controls
- **Health Panel**: Fitness metrics, health tracking, wellness insights
- **Workshop Panel**: Equipment status, 3D printing, robot control
- **Finance Panel**: Budget tracking, expense management, investments
- **Settings**: System configuration and preferences

### Keyboard Shortcuts

- `Ctrl+V`: Toggle voice recognition
- `Ctrl+Shift+D`: Go to Dashboard
- `Ctrl+Shift+S`: Go to Security Panel
- `Ctrl+Shift+H`: Go to Health Panel
- `Ctrl+Shift+W`: Go to Workshop Panel
- `Ctrl+Shift+F`: Go to Finance Panel

## 🔧 Configuration

### Voice Settings

```python
# backend/config/settings.py
WAKE_WORD = "vaynsar"  # Change wake word
VOICE_CONFIDENCE_THRESHOLD = 0.8  # Adjust recognition sensitivity
WHISPER_MODEL = "base"  # Options: tiny, base, small, medium, large
TTS_VOICE = "en_GB-alan-medium"  # British accent voice
```

### AI Model Configuration

```bash
# Switch to different LLM models
ollama pull mistral
ollama pull codellama

# Update environment variable
LLM_MODEL=mistral
```

### Smart Home Integration

1. Install Home Assistant
2. Configure devices in Home Assistant
3. Generate Long-Lived Access Token
4. Update `HOMEASSISTANT_URL` and `HOMEASSISTANT_TOKEN` in `.env`

### Security Camera Setup

1. Configure RTSP camera streams in Home Assistant
2. Update camera configurations in security module
3. Ensure cameras are accessible on the network

## 🔌 API Reference

### REST Endpoints

#### Chat & Voice
- `POST /api/v1/chat` - Process text message
- `POST /api/v1/voice/process` - Process voice input
- `GET /api/v1/chat/history/{session_id}` - Get conversation history

#### Smart Home
- `GET /api/v1/smarthome/devices` - List all devices
- `POST /api/v1/smarthome/devices/{device_id}/control` - Control device

#### Security
- `GET /api/v1/security/status` - Get security status
- `POST /api/v1/security/lockdown` - Activate/deactivate lockdown
- `GET /api/v1/security/events` - Get security events

#### Health
- `GET /api/v1/health/metrics` - Get health metrics
- `POST /api/v1/health/metrics` - Add health metric
- `GET /api/v1/health/status` - Get health status

#### Workshop
- `GET /api/v1/workshop/status` - Get workshop status
- `POST /api/v1/workshop/3dprint` - Start 3D print job
- `POST /api/v1/workshop/robot/{robot_name}/command` - Control robots

### WebSocket Events

#### Client → Server
```javascript
{
  "type": "text_input",
  "message": "Turn on the lights"
}

{
  "type": "voice_input", 
  "audio_data": "base64_encoded_audio"
}

{
  "type": "command",
  "command": "get_status",
  "params": {}
}
```

#### Server → Client
```javascript
{
  "type": "voice_response",
  "data": {
    "response": "Lights have been turned on",
    "intent": "control_lights",
    "confidence": 0.95
  }
}

{
  "type": "system_alert",
  "alert_type": "security",
  "message": "Motion detected at front door",
  "severity": "medium"
}
```

## 🧪 Development

### Project Structure

```
vaynsar/
├── backend/                 # Python FastAPI backend
│   ├── core/               # Core AI components
│   │   ├── nlp_engine.py   # Natural language processing
│   │   ├── stt_engine.py   # Speech-to-text
│   │   ├── tts_engine.py   # Text-to-speech
│   │   └── conversation.py # Conversation management
│   ├── modules/            # Feature modules
│   │   ├── smart_home.py   # Smart home control
│   │   ├── security.py     # Security monitoring
│   │   ├── health.py       # Health tracking
│   │   ├── workshop.py     # Workshop automation
│   │   └── finance.py      # Financial management
│   ├── api/                # API routes and WebSocket
│   │   ├── routes.py       # REST API endpoints
│   │   └── websocket.py    # WebSocket manager
│   ├── integrations/       # External integrations
│   │   └── database.py     # Database operations
│   └── main.py             # Application entry point
├── frontend/               # React TypeScript frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── hooks/          # Custom React hooks
│   │   ├── styles/         # Styled components and themes
│   │   └── App.tsx         # Main application component
│   └── public/             # Static assets
├── config/                 # Configuration files
├── data/                   # Data storage
├── models/                 # AI model files (gitignored)
├── docs/                   # Documentation
└── docker-compose.yml      # Container orchestration
```

### Running Tests

```bash
# Backend tests
cd backend
python -m pytest tests/ -v

# Frontend tests  
cd frontend
npm test

# Integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

### Code Quality

```bash
# Backend linting
cd backend
black .
flake8 .

# Frontend linting
cd frontend
npm run lint
npm run type-check
```

### Adding New Modules

1. Create module file in `backend/modules/`
2. Implement required methods: `initialize()`, `handle_command()`, `get_status()`, `cleanup()`
3. Register module in `ActionExecutor`
4. Add API endpoints in `api/routes.py`
5. Create frontend components
6. Update documentation

## 🐳 Docker Configuration

### Services Overview

- **backend**: FastAPI application server
- **frontend**: React development/production server
- **postgres**: PostgreSQL database
- **redis**: Redis cache
- **ollama**: LLM inference server
- **homeassistant**: Home automation platform (optional)

### Custom Docker Images

Build custom images:

```bash
# Backend image
docker build -t vaynsar/backend ./backend

# Frontend image  
docker build -t vaynsar/frontend ./frontend
```

### Environment Variables

See `.env.example` for all available configuration options.

### Volumes and Persistence

- `postgres_data`: Database storage
- `redis_data`: Cache storage  
- `ollama_data`: AI model storage
- `./models`: Local model directory
- `./data`: Application data
- `./config`: Configuration files

## 🔒 Security Considerations

### Data Privacy
- All voice data processed locally (no cloud)
- Conversation logs encrypted at rest
- User data never shared with third parties
- Optional conversation history deletion

### Network Security
- API endpoints protected with authentication
- WebSocket connections secured with tokens
- Database connections encrypted
- HTTPS/WSS in production

### Access Control
- Role-based permissions system
- API rate limiting
- Session management
- Secure password hashing

### Security Best Practices
```bash
# Change default passwords
# Use strong secret keys
# Enable firewall rules
# Regular security updates
# Monitor access logs
```

## 📊 Monitoring & Logging

### System Metrics
- CPU, memory, disk usage
- API response times
- WebSocket connection count
- AI model inference latency
- Database query performance

### Logging Configuration
```python
# backend/config/logging.py
LOGGING = {
    'version': 1,
    'handlers': {
        'file': {
            'class': 'logging.FileHandler',
            'filename': 'logs/vaynsar.log',
            'level': 'INFO'
        }
    }
}
```

### Health Checks
- `/health` endpoint for service status
- Database connectivity checks
- AI model availability verification
- External service integration status

## 🚨 Troubleshooting

### Common Issues

#### Voice Recognition Not Working
```bash
# Check microphone permissions
# Verify Whisper model installation
# Test audio input levels
# Check browser microphone access
```

#### AI Model Loading Errors
```bash
# Ensure sufficient RAM (8GB+ for LLaMA 3)
# Check Ollama service status: ollama list
# Verify model download: ollama pull llama3
# Check GPU compatibility (CUDA for NVIDIA)
```

#### Database Connection Issues
```bash
# Verify PostgreSQL is running
# Check connection string in .env
# Ensure database exists: createdb vaynsar
# Check firewall rules
```

#### WebSocket Connection Problems
```bash
# Check CORS configuration
# Verify WebSocket URL in frontend
# Test with browser developer tools
# Check firewall/proxy settings
```

### Debug Mode

Enable debug logging:
```bash
DEBUG=true
LOG_LEVEL=DEBUG
```

View detailed logs:
```bash
docker-compose logs -f backend
tail -f logs/vaynsar.log
```

### Performance Optimization

#### AI Inference Speed
- Use GPU acceleration (CUDA/ROCm)
- Optimize model quantization
- Adjust batch sizes
- Use faster models for development

#### Database Performance
- Enable connection pooling
- Add database indexes
- Optimize query patterns
- Use Redis caching

#### Frontend Performance
- Enable React production build
- Optimize Three.js rendering
- Implement component lazy loading
- Use service workers for caching

## 🤝 Contributing

We welcome contributions to VAYNSAR! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Code Standards

- Follow PEP 8 for Python code
- Use TypeScript for frontend development
- Write comprehensive tests
- Document new features
- Follow semantic versioning

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenAI** for Whisper speech recognition
- **Meta** for LLaMA language models
- **Mistral AI** for Mistral models
- **Ollama** for local LLM deployment
- **Home Assistant** for smart home integration
- **Three.js** for 3D graphics
- **FastAPI** for the backend framework
- **React** for the frontend framework

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/suryansh/vaynsar/issues)
- **Discussions**: [GitHub Discussions](https://github.com/suryansh/vaynsar/discussions)
- **Email**: support@vaynsar.ai

## 🗺️ Roadmap

### Version 1.1 (Q1 2024)
- [ ] Advanced voice training and personalization
- [ ] Mobile app for remote control
- [ ] Enhanced security with facial recognition
- [ ] Workshop robot physical integration

### Version 1.2 (Q2 2024)
- [ ] AR/VR interface support
- [ ] Advanced health monitoring integrations
- [ ] Multi-user support with profiles
- [ ] Plugin system for custom modules

### Version 2.0 (Q3 2024)
- [ ] Physical holographic projection
- [ ] Advanced robotics integration
- [ ] Brain-computer interface support
- [ ] Quantum computing integration

---

<div align="center">

**Built with ❤️ by the VAYNSAR Team**

*"The future is now, and it speaks with a British accent."*

</div>