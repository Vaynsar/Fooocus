# VAYNSAR Setup Guide

This guide will walk you through setting up VAYNSAR from scratch.

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Hardware Setup](#hardware-setup)
3. [Software Installation](#software-installation)
4. [Configuration](#configuration)
5. [First Run](#first-run)
6. [Troubleshooting](#troubleshooting)

## System Requirements

### Minimum Requirements
- **OS**: Ubuntu 22.04 LTS, Windows 10/11, or macOS 12+
- **CPU**: Intel i5 or AMD Ryzen 5
- **RAM**: 16GB
- **Storage**: 250GB SSD
- **Network**: Stable internet connection

### Recommended Requirements
- **OS**: Ubuntu 22.04 LTS
- **CPU**: Intel i7/i9 or AMD Ryzen 7/9
- **RAM**: 32GB or more
- **GPU**: NVIDIA RTX 3060 or better (for AI acceleration)
- **Storage**: 500GB NVMe SSD
- **Network**: Gigabit Ethernet

## Hardware Setup

### Required Hardware
1. **Microphone**: Quality microphone for voice input
   - Recommended: Blue Yeti, Rode NT-USB, or similar
   - Minimum: Built-in laptop mic (limited quality)

2. **Speakers**: For voice output
   - Recommended: Quality speakers or headphones
   - Minimum: Built-in speakers

3. **Display**: For holographic UI
   - Recommended: 27" or larger, 1440p or 4K
   - Minimum: 1080p display

### Optional Hardware
- **Security Cameras**: IP cameras with RTSP support
- **Smart Home Devices**: Compatible with Home Assistant
- **3D Printer**: With OctoPrint installed
- **CNC Machine**: With GRBL controller
- **Robotic Arm**: ROS-compatible manipulator

## Software Installation

### Step 1: Install Docker

#### Linux (Ubuntu)
```bash
# Update package index
sudo apt update

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER

# Install Docker Compose
sudo apt install docker-compose-plugin

# Verify installation
docker --version
docker compose version
```

#### Windows
1. Download Docker Desktop from https://www.docker.com/products/docker-desktop
2. Run the installer
3. Restart your computer
4. Verify installation in PowerShell: `docker --version`

#### macOS
```bash
# Install via Homebrew
brew install --cask docker

# Or download from https://www.docker.com/products/docker-desktop
```

### Step 2: Install Ollama

#### Linux
```bash
curl https://ollama.ai/install.sh | sh
```

#### Windows
Download from https://ollama.ai/download/windows

#### macOS
```bash
curl https://ollama.ai/install.sh | sh
```

### Step 3: Download LLM Models

```bash
# Download LLaMA 3 (8B parameters, ~4.7GB)
ollama pull llama3

# Or download Mistral (7B parameters, ~4.1GB)
ollama pull mistral

# Verify models
ollama list
```

### Step 4: Clone VAYNSAR Repository

```bash
git clone https://github.com/yourusername/vaynsar.git
cd vaynsar
```

## Configuration

### Step 1: Create Environment File

```bash
cp .env.example .env
```

Edit `.env` with your favorite editor:

```bash
nano .env
# or
vim .env
# or
code .env
```

### Step 2: Configure Essential Settings

#### Database Configuration
```env
POSTGRES_USER=suryansh
POSTGRES_PASSWORD=your_secure_password_here
```

#### API Keys (Optional but Recommended)

1. **Weather API** (Free): https://openweathermap.org/api
   ```env
   WEATHER_API_KEY=your_api_key
   ```

2. **News API** (Free): https://newsapi.org/
   ```env
   NEWS_API_KEY=your_api_key
   ```

3. **Notification Services**:
   - Pushover: https://pushover.net/
   - Telegram: https://core.telegram.org/bots

### Step 3: Configure Voice Settings

Edit `config/config.yaml`:

```yaml
voice:
  wake_word: "vaynsar"  # Change to your preferred wake word
  language: "en-GB"     # Or "en-US" for American English
  model_size: "base"    # Options: tiny, base, small, medium, large
```

### Step 4: GPU Configuration (Optional)

If you have an NVIDIA GPU:

```bash
# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

## First Run

### Option 1: Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Option 2: Manual Start

#### Terminal 1: Start Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

#### Terminal 2: Start Frontend
```bash
cd frontend
npm install
npm run dev
```

### Accessing VAYNSAR

1. **Web Interface**: http://localhost:3000
2. **API Documentation**: http://localhost:8000/docs
3. **Backend API**: http://localhost:8000

### Initial Test

1. Open http://localhost:3000 in your browser
2. You should see the holographic interface
3. Type a command: "Hello VAYNSAR"
4. The system should respond

## Post-Installation Setup

### 1. Initialize Database

The database will be automatically initialized on first run. To manually initialize:

```bash
docker-compose exec postgres psql -U suryansh -d vaynsar -f /docker-entrypoint-initdb.d/init.sql
```

### 2. Download Voice Models

```bash
# Download Piper voice model (British English)
mkdir -p models/piper
cd models/piper
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_GB/alan/medium/en_GB-alan-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_GB/alan/medium/en_GB-alan-medium.onnx.json
```

### 3. Configure Smart Home (Optional)

If using Home Assistant:

1. Get a long-lived access token from Home Assistant
2. Add to `.env`:
   ```env
   HOME_ASSISTANT_URL=http://your-ha-instance:8123
   HOME_ASSISTANT_TOKEN=your_token
   ```

### 4. Set Up Security Cameras (Optional)

Add camera configurations to backend:

```python
# In backend, edit or create camera_config.py
CAMERAS = [
    {
        "id": "cam_001",
        "name": "Front Door",
        "url": "rtsp://admin:password@192.168.1.100:554/stream1",
        "location": "entrance"
    },
    # Add more cameras...
]
```

## Troubleshooting

### Docker Issues

**Problem**: Permission denied
```bash
# Solution: Add user to docker group
sudo usermod -aG docker $USER
# Log out and log back in
```

**Problem**: Port already in use
```bash
# Solution: Check what's using the port
sudo lsof -i :8000
# Kill the process or change port in docker-compose.yml
```

### Ollama Issues

**Problem**: Cannot connect to Ollama
```bash
# Check if Ollama is running
systemctl status ollama

# Restart Ollama
systemctl restart ollama
```

**Problem**: Model not found
```bash
# List available models
ollama list

# Pull the model again
ollama pull llama3
```

### Audio Issues

**Problem**: Microphone not detected
```bash
# Linux: Check audio devices
arecord -l

# Test recording
arecord -d 5 test.wav

# Play back
aplay test.wav
```

**Problem**: No audio output
```bash
# Linux: Check playback devices
aplay -l

# Test speaker
speaker-test -t wav -c 2
```

### Database Issues

**Problem**: Cannot connect to database
```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart database
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Frontend Issues

**Problem**: Blank screen
```bash
# Check browser console for errors
# Clear cache and refresh
# Check if backend is running
curl http://localhost:8000/api/status
```

### Performance Issues

**Problem**: Slow response times
- Reduce Whisper model size: `tiny` or `base`
- Use smaller LLM: `mistral` instead of `llama3`
- Close unnecessary applications
- Consider GPU acceleration

## Next Steps

1. **Voice Training**: Test voice recognition with various phrases
2. **Smart Home Setup**: Connect your devices
3. **Security Configuration**: Set up cameras and sensors
4. **Customization**: Modify personality and UI theme
5. **Automation**: Create custom scenes and routines

## Getting Help

- **Documentation**: See README.md for detailed information
- **GitHub Issues**: Report bugs and request features
- **Discord**: Join our community server
- **Email**: support@vaynsar.example.com

## Safety and Security

⚠️ **Important Security Notes**:

1. Change all default passwords
2. Use strong passwords for all services
3. Enable firewall rules
4. Keep software updated
5. Use HTTPS in production
6. Backup data regularly
7. Review security camera placement laws
8. Respect privacy when using surveillance features

---

**Congratulations!** You've successfully set up VAYNSAR. Enjoy your AI assistant!
