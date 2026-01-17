#!/bin/bash
# Quick Start Script - Run this first!

set -e

echo "🚀 Starting Local AI Setup..."
echo ""

# Step 1: Check Python
echo "✓ Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.9+"
    exit 1
fi
python3 --version

echo ""
echo "✓ Checking Ollama..."
if ! command -v ollama &> /dev/null; then
    echo ""
    echo "⚠️  Ollama not found!"
    echo ""
    echo "Please install Ollama from: https://ollama.ai"
    echo "Then run: ollama serve"
    exit 1
fi
ollama --version

echo ""
echo "✓ Starting Ollama in background..."
if pgrep -f "ollama serve" > /dev/null; then
    echo "   Ollama is already running ✓"
else
    ollama serve > /tmp/ollama.log 2>&1 &
    sleep 5
    echo "   Ollama started ✓"
fi

echo ""
echo "✓ Running setup script..."
python3 setup_models.py

echo ""
echo "=========================================="
echo "✨ Setup Complete!"
echo "=========================================="
echo ""
echo "Next: Start the API server with:"
echo ""
echo "  python -m uvicorn apps.api.main:app --reload"
echo ""
echo "Then visit: http://localhost:8000/docs"
echo ""
