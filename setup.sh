#!/bin/bash

# Email Knowledge Base POC - Setup Script

set -e

echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                              ║"
echo "║              Email Knowledge Base POC - Setup Script                        ║"
echo "║                                                                              ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $python_version found"
echo ""

# Check Docker
echo "Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi
echo "✓ Docker found"
echo ""

# Check Docker Compose
echo "Checking Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi
echo "✓ Docker Compose found"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ pip upgraded"
echo ""

# Install dependencies
echo "Installing Python dependencies (this may take a few minutes)..."
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Start Milvus
echo "Starting Milvus with Docker Compose..."
docker-compose up -d
echo "✓ Milvus stack started"
echo ""

# Wait for Milvus to be ready
echo "Waiting for Milvus to be ready (this may take up to 2 minutes)..."
sleep 30
echo "✓ Milvus should be ready"
echo ""

# Generate mock attachments
echo "Generating mock attachments..."
cd tests
python generate_mock_attachments.py > /dev/null 2>&1
cd ..
echo "✓ Mock attachments generated"
echo ""

# Check Ollama
echo "Checking Ollama..."
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama is not installed."
    echo "   Please install from: https://ollama.ai/download"
    echo "   Then run: ollama pull llama3.1"
    echo ""
else
    echo "✓ Ollama found"
    echo ""

    # Check if model is available
    echo "Checking for llama3.1 model..."
    if ollama list | grep -q "llama3.1"; then
        echo "✓ llama3.1 model found"
    else
        echo "Pulling llama3.1 model (this may take several minutes)..."
        ollama pull llama3.1
        echo "✓ llama3.1 model downloaded"
    fi
    echo ""
fi

echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                           SETUP COMPLETE!                                    ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo ""
echo "1. Make sure Ollama is running (it should start automatically)"
echo ""
echo "2. Start the API server:"
echo "   python -m app.main"
echo ""
echo "3. In another terminal, run the demo:"
echo "   python tests/demo_scenarios.py"
echo ""
echo "4. Or access the API documentation:"
echo "   http://localhost:8000/docs"
echo ""
echo "Happy coding! 🚀"
