#!/bin/bash

# VAYNSAR Setup Script
# This script sets up the VAYNSAR AI Assistant system

set -e

echo "🚀 VAYNSAR AI Assistant Setup"
echo "=============================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   print_error "This script should not be run as root"
   exit 1
fi

# Check system requirements
print_status "Checking system requirements..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    print_warning "Node.js is not installed. Installing Node.js..."
    curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
    sudo apt-get install -y nodejs
fi

print_success "System requirements check passed"

# Create necessary directories
print_status "Creating directories..."
mkdir -p models data logs config ssl homeassistant_config
print_success "Directories created"

# Set up Python virtual environment
print_status "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
print_success "Virtual environment created"

# Install Python dependencies
print_status "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
print_success "Python dependencies installed"

# Install Node.js dependencies
print_status "Installing Node.js dependencies..."
cd frontend
npm install
cd ..
print_success "Node.js dependencies installed"

# Create environment file
print_status "Creating environment configuration..."
cat > .env << EOF
# VAYNSAR Configuration
POSTGRES_DB=vaynsar
POSTGRES_USER=suryansh
POSTGRES_PASSWORD=secure_password
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

REDIS_HOST=redis
REDIS_PORT=6379

OLLAMA_HOST=ollama
OLLAMA_PORT=11434

# Home Assistant
HOMEASSISTANT_URL=http://homeassistant:8123
HOMEASSISTANT_TOKEN=your_homeassistant_token

# Security
SECURITY_KEY=your_security_key_here
ENCRYPTION_KEY=your_encryption_key_here

# API Keys (add your actual keys)
OPENAI_API_KEY=your_openai_key_here
TWILIO_ACCOUNT_SID=your_twilio_sid_here
TWILIO_AUTH_TOKEN=your_twilio_token_here

# Development
DEBUG=true
LOG_LEVEL=INFO
EOF
print_success "Environment configuration created"

# Create Home Assistant configuration
print_status "Creating Home Assistant configuration..."
cat > homeassistant_config/configuration.yaml << EOF
# Home Assistant configuration for VAYNSAR
default_config:

# Text to speech
tts:
  - platform: google_translate

# Media player
media_player:
  - platform: spotify
    client_id: !secret spotify_client_id
    client_secret: !secret spotify_client_secret

# Light
light:
  - platform: demo

# Climate
climate:
  - platform: demo

# Lock
lock:
  - platform: demo

# Camera
camera:
  - platform: demo

# Automation
automation: !include automations.yaml
script: !include scripts.yaml
scene: !include scenes.yaml

# Groups
group: !include groups.yaml

# Lovelace
lovelace:
  mode: yaml
  resources: !include lovelace/resources.yaml
  dashboards: !include lovelace/dashboards.yaml
EOF
print_success "Home Assistant configuration created"

# Create secrets file
cat > homeassistant_config/secrets.yaml << EOF
# Home Assistant secrets
spotify_client_id: your_spotify_client_id
spotify_client_secret: your_spotify_client_secret
EOF

# Create SSL certificates (self-signed for development)
print_status "Creating SSL certificates..."
if [ ! -f ssl/cert.pem ]; then
    openssl req -x509 -newkey rsa:4096 -keyout ssl/key.pem -out ssl/cert.pem -days 365 -nodes -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
    print_success "SSL certificates created"
else
    print_warning "SSL certificates already exist"
fi

# Build Docker images
print_status "Building Docker images..."
docker-compose build
print_success "Docker images built"

# Start services
print_status "Starting VAYNSAR services..."
docker-compose up -d postgres redis ollama
print_success "Database and cache services started"

# Wait for services to be ready
print_status "Waiting for services to be ready..."
sleep 10

# Initialize database
print_status "Initializing database..."
docker-compose exec postgres psql -U suryansh -d vaynsar -f /docker-entrypoint-initdb.d/init.sql
print_success "Database initialized"

# Start all services
print_status "Starting all VAYNSAR services..."
docker-compose up -d
print_success "All services started"

# Check service status
print_status "Checking service status..."
docker-compose ps

# Display access information
echo ""
echo "🎉 VAYNSAR Setup Complete!"
echo "=========================="
echo ""
echo "Access URLs:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  Home Assistant: http://localhost:8123"
echo "  Database: localhost:5432"
echo ""
echo "Default credentials:"
echo "  Database: suryansh / secure_password"
echo "  Home Assistant: Create account on first visit"
echo ""
echo "Next steps:"
echo "1. Visit http://localhost:3000 to access VAYNSAR"
echo "2. Configure your Home Assistant integration"
echo "3. Add your API keys to the .env file"
echo "4. Customize settings in the web interface"
echo ""
echo "To stop VAYNSAR: docker-compose down"
echo "To view logs: docker-compose logs -f"
echo "To restart: docker-compose restart"
echo ""
print_success "Setup completed successfully!"