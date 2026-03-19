#!/bin/bash

set -e

echo "=========================================="
echo "  GitHub Repository Explainer Setup"
echo "=========================================="
echo ""

check_command() {
    if ! command -v $1 &> /dev/null; then
        echo "❌ $1 is not installed"
        return 1
    else
        echo "✅ $1 is installed"
        return 0
    fi
}

echo "Checking prerequisites..."
echo ""

MISSING_DEPS=0

if ! check_command docker; then
    MISSING_DEPS=1
fi

if check_command docker; then
    if ! docker compose version &> /dev/null; then
        echo "⚠️  docker compose not available (using legacy docker-compose check)"
        if ! check_command docker-compose; then
            MISSING_DEPS=1
        fi
    fi
else
    MISSING_DEPS=1
fi

if ! check_command python3; then
    MISSING_DEPS=1
fi

echo ""

if [ $MISSING_DEPS -eq 1 ]; then
    echo "❌ Missing dependencies. Please install the required tools."
    echo ""
    echo "Installation guides:"
    echo "  Docker: https://docs.docker.com/get-docker/"
    echo "  Docker Compose: https://docs.docker.com/compose/install/"
    echo "  Python 3: https://www.python.org/downloads/"
    exit 1
fi

echo "All prerequisites are installed!"
echo ""

read -p "Do you want to use Docker deployment? (y/n): " use_docker

if [ "$use_docker" = "y" ] || [ "$use_docker" = "Y" ]; then
    echo ""
    echo "Setting up with Docker..."
    echo ""
    
    if [ ! -f .env ]; then
        echo "Creating .env file..."
        cp .env.example .env
    fi
    
    echo "Building Docker images..."
    docker-compose build
    
    echo ""
    echo "Starting services..."
    docker-compose up -d
    
    echo ""
    echo "Waiting for services to start..."
    sleep 10
    
    echo ""
    echo "Pulling Ollama models (this may take a few minutes)..."
    docker-compose exec ollama ollama pull deepseek-coder
    docker-compose exec ollama ollama pull nomic-embed-text
    
    echo ""
    echo "=========================================="
    echo "  ✅ Setup Complete!"
    echo "=========================================="
    echo ""
    echo "Web UI: http://localhost:8501"
    echo "Ollama API: http://localhost:11434"
    echo ""
    echo "Useful commands:"
    echo "  make logs      - View logs"
    echo "  make down      - Stop services"
    echo "  make restart   - Restart services"
    echo "  make cli       - Use CLI interface"
    echo ""
    
else
    echo ""
    echo "Setting up for local development..."
    echo ""
    
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    echo "Installing Python dependencies..."
    pip install -r requirements.txt
    
    if [ ! -f .env ]; then
        echo "Creating .env file..."
        cp .env.example .env
    fi
    
    echo ""
    echo "=========================================="
    echo "  ✅ Setup Complete!"
    echo "=========================================="
    echo ""
    echo "Before running, ensure Ollama is installed and running:"
    echo "  1. Install Ollama: https://ollama.ai/"
    echo "  2. Pull models:"
    echo "     ollama pull deepseek-coder"
    echo "     ollama pull nomic-embed-text"
    echo ""
    echo "To run the application:"
    echo "  source venv/bin/activate"
    echo "  streamlit run src/app.py"
    echo ""
    echo "Or use the CLI:"
    echo "  python src/cli.py <github-url>"
    echo ""
fi
