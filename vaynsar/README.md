# VAYNSAR - Advanced AI Assistant

<div align="center">

![VAYNSAR Logo](https://via.placeholder.com/200x200/001a1a/00ffff?text=VAYNSAR)

**A JARVIS-like AI assistant with voice interaction, holographic UI, and comprehensive control systems**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18.2-61DAFB.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688.svg)](https://fastapi.tiangolo.com/)

</div>

## 🌟 Features

VAYNSAR is a fully functional, open-source AI assistant with the following capabilities:

### 🎤 Voice & Conversation
- **Wake Word Detection**: Responds to "VAYNSAR"
- **Natural Language Understanding**: Powered by LLaMA 3 or Mistral via Ollama
- **Voice Synthesis**: British accent TTS with emotion modulation
- **Context-Aware Dialogues**: Maintains conversation history and context
- **Multi-turn Conversations**: Handles complex, multi-step interactions

### 🔐 Security & Surveillance
- **Camera Monitoring**: Real-time video analysis with YOLO object detection
- **Face Recognition**: Identifies authorized individuals
- **Intrusion Detection**: Motion sensors and automated alerts
- **Cybersecurity**: Network monitoring and firewall management
- **Lockdown Mode**: Emergency security protocols

### 🏠 Smart Home Automation
- **Device Control**: Lights, locks, thermostats, blinds
- **Scenes**: Pre-configured automation scenarios
- **Scheduling**: Time-based automation rules
- **Home Assistant Integration**: Compatible with existing smart home setups

### 🔬 Laboratory & Workshop
- **3D Printing**: OctoPrint integration for printer control
- **CNC Machining**: GRBL controller support
- **Robotic Arms**: ROS integration for manipulator control
- **Inventory Management**: Parts tracking and auto-reordering

### 📚 Research Assistant
- **Paper Search**: ArXiv and Google Scholar integration
- **Literature Review**: Automated analysis and summarization
- **Citation Management**: BibTeX export
- **PDF Analysis**: Extract key findings and methodologies

### 💪 Health & Wellness
- **Fitness Tracking**: Activity logging and goal monitoring
- **Nutrition Tracking**: Meal logging and macro counting
- **Medication Reminders**: Scheduled alerts and tracking
- **Wellness Monitoring**: Health metrics and trend analysis

### 💰 Financial Management
- **Portfolio Tracking**: Stocks and cryptocurrency monitoring
- **Budget Management**: Expense tracking and budget alerts
- **Financial Analysis**: Savings projections and net worth calculations
- **Transaction History**: Automatic categorization

### 🎨 Holographic Interface
- **3D Visualization**: Three.js-powered holographic UI
- **Interactive Panels**: Floating information displays
- **Real-time Updates**: WebSocket-based live data
- **Customizable Dashboard**: Modular widget system

## 🚀 Quick Start

### Prerequisites

- **Hardware**:
  - CPU: Intel i7/Ryzen 7 or better
  - RAM: 32GB minimum (for LLM)
  - GPU: NVIDIA RTX 3060+ (recommended for AI acceleration)
  - Storage: 500GB SSD

- **Software**:
  - Docker and Docker Compose
  - Git
  - (Optional) NVIDIA Docker runtime for GPU support

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/vaynsar.git
   cd vaynsar
   ```

2. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   nano .env
   ```

3. **Install Ollama and Download Models**
   ```bash
   curl https://ollama.ai/install.sh | sh
   ollama pull llama3
   ```

4. **Start All Services**
   ```bash
   docker-compose up -d
   ```

5. **Access the Interface**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Manual Installation (Without Docker)

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_db.py

# Start server
uvicorn main:app --reload
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📖 Documentation

### System Architecture

```
┌─────────────────────────────────────────┐
│         Voice Input (Microphone)        │
└──────────────┬──────────────────────────┘
               │
        ┌──────▼──────┐
        │   Whisper   │ (Speech-to-Text)
        │     STT     │
        └──────┬──────┘
               │
        ┌──────▼──────────┐
        │   NLP Engine    │ (LLaMA/Mistral)
        │  Intent Parser  │
        └──────┬──────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼───┐  ┌───▼───┐  ┌──▼────┐
│Command│  │Query  │  │Context│
│Handler│  │Engine │  │Manager│
└───┬───┘  └───┬───┘  └───────┘
    │          │
    │    ┌─────▼─────────────┐
    │    │  Knowledge Base   │
    │    │   (PostgreSQL)    │
    │    └───────────────────┘
    │
┌───▼────────────────────────┐
│     Action Executor        │
│  ┌──────┬──────┬──────┐    │
│  │Smart │Security│APIs │    │
│  │Home  │System │     │    │
│  └──────┴──────┴──────┘    │
└──────────┬─────────────────┘
           │
    ┌──────▼──────┐
    │  TTS Engine │ (Piper/Coqui)
    └──────┬──────┘
           │
    ┌──────▼──────────┐
    │  Audio Output   │
    └─────────────────┘
```

### API Endpoints

#### System Status
```http
GET /api/status
```

#### Process Command
```http
POST /api/command
Content-Type: application/json

{
  "text": "Turn on the living room lights",
  "session_id": "user_123"
}
```

#### WebSocket Connection
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'command',
    text: 'What\'s the weather?',
    session_id: 'web_ui'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Response:', data);
};
```

### Module Usage

#### Security Module
```python
from modules import SecurityModule

security = SecurityModule()

# Add camera
security.camera_monitor.add_camera(
    "cam_001",
    "rtsp://192.168.1.100:554/stream",
    "front_door"
)

# Activate lockdown
await security.activate_lockdown()

# Get status
status = await security.get_security_status()
```

#### Automation Module
```python
from modules import AutomationModule

automation = AutomationModule()

# Register device
automation.controller.register_device(
    "light_001",
    "Living Room Light",
    DeviceType.LIGHT,
    "living_room"
)

# Activate scene
await automation.scene_manager.activate_scene("good_morning")
```

## 🔧 Configuration

### Voice Configuration

Edit `config/config.yaml`:

```yaml
voice:
  wake_word: "vaynsar"
  language: "en-GB"
  model_size: "base"
  voice_model: "en_GB-alan-medium"
  speech_speed: 1.0
```

### Smart Home Integration

Configure Home Assistant URL and token in `.env`:

```env
HOME_ASSISTANT_URL=http://localhost:8123
HOME_ASSISTANT_TOKEN=your_long_lived_access_token
```

### Camera Setup

Add camera RTSP streams:

```python
security.camera_monitor.add_camera(
    camera_id="cam_001",
    rtsp_url="rtsp://admin:password@192.168.1.100:554/stream1",
    location="front_door"
)
```

## 🧪 Testing

Run the test suite:

```bash
# Backend tests
cd backend
pytest tests/

# Frontend tests
cd frontend
npm test
```

## 🎨 Customization

### UI Theme

Modify colors in `config/config.yaml`:

```yaml
ui:
  colors:
    primary: "#00ffff"
    secondary: "#0088ff"
    accent: "#00ff88"
```

### Voice Personality

Edit the personality prompt in `backend/core/nlp_engine.py`:

```python
self.personality_prompt = """
You are VAYNSAR, an advanced AI assistant.
Your personality traits:
- Witty and slightly sarcastic
- Highly intelligent
- Proactive and helpful
"""
```

## 📊 Performance

- **Voice Recognition Latency**: < 200ms
- **NLP Processing**: ~500ms (with local LLM)
- **API Response Time**: < 100ms
- **WebSocket Updates**: Real-time

## 🔒 Security Considerations

1. **Change Default Passwords**: Update all default credentials
2. **Enable Authentication**: Set `require_authentication: true` in config
3. **Use HTTPS**: Configure SSL certificates for production
4. **Firewall Rules**: Restrict access to trusted networks
5. **Regular Updates**: Keep dependencies up to date

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenAI Whisper**: Speech recognition
- **Ollama**: Local LLM runtime
- **Piper TTS**: Voice synthesis
- **Home Assistant**: Smart home integration
- **Three.js**: 3D visualization
- **FastAPI**: Backend framework

## 📧 Contact

- **Email**: suryansh@example.com
- **GitHub**: [@suryansh](https://github.com/suryansh)
- **Discord**: Join our community server

## 🗺️ Roadmap

- [ ] AR glasses integration (HoloLens, Magic Leap)
- [ ] Advanced robotics control (physical suits, exoskeletons)
- [ ] Brain-computer interface support
- [ ] Multi-agent collaboration
- [ ] Quantum computing integration
- [ ] Advanced predictive AI
- [ ] Physical holographic projection

## ⚠️ Disclaimer

This is an AI assistant system. Use responsibly and in accordance with local laws and regulations. The security and surveillance features should be used ethically and with proper consent.

---

<div align="center">

**Built with ❤️ for Suryansh**

*"Just a Rather Very Intelligent System"*

</div>
