# VAYNSAR Setup Guide

This guide will help you set up VAYNSAR, the advanced AI assistant, on your system.

## Prerequisites

Before starting, ensure you have the following installed:

- **Docker** (version 20.10 or later)
- **Docker Compose** (version 2.0 or later)
- **Python 3.11+**
- **Node.js 18+**
- **Git**

### System Requirements

- **CPU**: Intel i7/Ryzen 7 or better (for AI processing)
- **RAM**: 16GB minimum (32GB recommended for optimal performance)
- **Storage**: 50GB free space
- **GPU**: NVIDIA RTX 3060+ (optional, for faster AI inference)
- **OS**: Ubuntu 20.04+, macOS 10.15+, or Windows 10+

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/suryansh/vaynsar.git
cd vaynsar
```

### 2. Run the Setup Script

```bash
./setup.sh
```

This script will:
- Check system requirements
- Install dependencies
- Create necessary directories
- Set up configuration files
- Build Docker images
- Start all services

### 3. Access VAYNSAR

Once setup is complete, you can access:

- **Main Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Home Assistant**: http://localhost:8123

## Manual Setup

If you prefer to set up manually or the script fails:

### 1. Install Dependencies

```bash
# Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Node.js dependencies
cd frontend
npm install
cd ..
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Start Services

```bash
# Start database and cache
docker-compose up -d postgres redis ollama

# Wait for services to be ready
sleep 10

# Initialize database
docker-compose exec postgres psql -U suryansh -d vaynsar -f /docker-entrypoint-initdb.d/init.sql

# Start all services
docker-compose up -d
```

## Configuration

### Environment Variables

Edit the `.env` file to configure VAYNSAR:

```env
# Database
POSTGRES_DB=vaynsar
POSTGRES_USER=suryansh
POSTGRES_PASSWORD=your_secure_password

# AI Services
OLLAMA_HOST=ollama
OPENAI_API_KEY=your_openai_key

# Home Assistant
HOMEASSISTANT_URL=http://homeassistant:8123
HOMEASSISTANT_TOKEN=your_homeassistant_token

# Security
SECURITY_KEY=your_security_key
ENCRYPTION_KEY=your_encryption_key
```

### Home Assistant Integration

1. Access Home Assistant at http://localhost:8123
2. Create an account
3. Generate a long-lived access token
4. Add the token to your `.env` file
5. Configure your smart home devices

### Voice Recognition

VAYNSAR uses Whisper for speech recognition. The model will be downloaded automatically on first use.

### Text-to-Speech

Piper TTS is used for voice synthesis. Configure voice settings in the web interface.

## Usage

### Voice Commands

- **Wake Word**: "VAYNSAR" (configurable)
- **Examples**:
  - "VAYNSAR, turn on the lights"
  - "VAYNSAR, what's the weather?"
  - "VAYNSAR, show me the security cameras"

### Web Interface

The holographic web interface provides:
- Real-time system monitoring
- Voice interaction
- Smart home control
- Security camera feeds
- Research tools
- Financial tracking

### API Usage

VAYNSAR provides a REST API for integration:

```bash
# Get system status
curl http://localhost:8000/api/status

# Send text message
curl -X POST http://localhost:8000/api/message \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello VAYNSAR"}'
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: Ensure ports 3000, 8000, 5432, and 6379 are available
2. **Memory issues**: Increase Docker memory limit to at least 8GB
3. **Permission errors**: Run `sudo chown -R $USER:$USER .` in the project directory

### Logs

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Reset Everything

```bash
# Stop all services
docker-compose down

# Remove all data
docker-compose down -v
docker system prune -a

# Restart setup
./setup.sh
```

## Development

### Backend Development

```bash
# Activate virtual environment
source venv/bin/activate

# Run backend in development mode
cd backend
python main.py
```

### Frontend Development

```bash
# Start frontend development server
cd frontend
npm start
```

### Adding New Modules

1. Create module in `backend/modules/`
2. Add to `ActionExecutor` in `backend/core/action_executor.py`
3. Update API endpoints in `backend/main.py`
4. Add UI components in `frontend/src/components/`

## Security

### Production Deployment

For production deployment:

1. Change all default passwords
2. Use proper SSL certificates
3. Configure firewall rules
4. Enable authentication
5. Set up monitoring and logging
6. Regular security updates

### Data Privacy

- All data is stored locally
- No data is sent to external services (except configured APIs)
- Voice data is processed locally
- Conversation logs can be disabled

## Support

- **Documentation**: [Wiki](https://github.com/suryansh/vaynsar/wiki)
- **Issues**: [GitHub Issues](https://github.com/suryansh/vaynsar/issues)
- **Discussions**: [GitHub Discussions](https://github.com/suryansh/vaynsar/discussions)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please read our [Contributing Guidelines](CONTRIBUTING.md) for details.

---

**Note**: This is a development version. For production use, additional security measures and configuration are required.