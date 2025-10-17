# VAYNSAR - Advanced AI Assistant

A JARVIS-like AI assistant for Suryansh with voice interaction, holographic UI, and comprehensive control systems.

## Features

- 🎤 **Voice Recognition**: Continuous wake word detection with Whisper
- 🧠 **Natural Language Processing**: Local LLaMA 3 integration via Ollama
- 🔊 **Text-to-Speech**: Natural voice synthesis with Piper TTS
- 🎨 **Holographic UI**: 3D interface built with React + Three.js
- 🏠 **Smart Home Control**: Home Assistant integration
- 🔒 **Security Systems**: Camera monitoring and threat detection
- 🔬 **Research Assistant**: Automated paper analysis and research
- 💰 **Financial Management**: Portfolio tracking and analysis
- 🏥 **Health Monitoring**: Fitness and wellness tracking
- 🤖 **Workshop Automation**: 3D printing and CNC control

## Quick Start

```bash
# Clone the repository
git clone https://github.com/suryansh/vaynsar.git
cd vaynsar

# Install Ollama
curl https://ollama.ai/install.sh | sh
ollama pull llama3

# Setup Python environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Setup Node.js environment
cd frontend
npm install
cd ..

# Start services
docker-compose up -d

# Start VAYNSAR
python backend/main.py
```

## Architecture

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

## Technology Stack

- **Backend**: Python (FastAPI) + Node.js
- **AI/ML**: Whisper, LLaMA 3, Ollama, OpenCV, YOLO
- **Frontend**: React + Three.js
- **Database**: PostgreSQL + Redis
- **Voice**: Piper TTS, Coqui TTS
- **Automation**: Home Assistant
- **Security**: OpenCV, face_recognition
- **3D Graphics**: Three.js, WebGL

## License

MIT License - Free and open source

## Contributing

Contributions welcome! Please read our contributing guidelines and code of conduct.

## Support

- GitHub Issues: Bug reports and feature requests
- Documentation: Comprehensive setup and usage guides
- Community: Discord server for support and discussions