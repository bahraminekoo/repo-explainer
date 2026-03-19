#!/bin/bash

echo "Docker Setup Diagnosis"
echo "====================="
echo ""

# Check if Docker is installed
if command -v docker &> /dev/null; then
    echo "✅ Docker is installed"
    docker --version
else
    echo "❌ Docker is not installed"
    echo "Please install Docker from: https://docs.docker.com/get-docker/"
    exit 1
fi

echo ""

# Check if Docker daemon is running
echo "Checking Docker daemon..."
if docker info &> /dev/null; then
    echo "✅ Docker daemon is running and accessible"
elif sudo docker info &> /dev/null 2>&1; then
    echo "⚠️  Docker daemon is running but requires sudo"
    echo ""
    echo "To use Docker without sudo, add your user to the docker group:"
    echo "  sudo usermod -aG docker $USER"
    echo "  newgrp docker  # Or log out and log back in"
    echo ""
    echo "For now, you can use: sudo make up"
else
    echo "❌ Docker daemon is not running"
    echo ""
    echo "Please start Docker:"
    echo "  sudo systemctl start docker"
    echo "  Or: sudo service docker start"
    exit 1
fi

echo ""

# Check Docker Compose (optional - not required!)
echo "Checking Docker Compose (optional - not required)..."
if docker compose version &> /dev/null; then
    echo "✅ Docker Compose available (but not needed)"
elif command -v docker-compose &> /dev/null; then
    echo "✅ Docker Compose available (but not needed)"
else
    echo "ℹ️  Docker Compose not found (but that's OK!)"
    echo "   This project uses plain Docker commands"
fi

echo ""
echo "=========================================="
echo "✅ Docker setup is ready!"
echo "=========================================="
echo ""
echo "You can now run:"
echo "  make build    # Build Docker images"
echo "  make up       # Start services (no Docker Compose needed!)"
echo ""
echo "Or use local setup (recommended):"
echo "  make install-local"
echo "  make run-local"
echo ""
