#!/bin/bash
"""
Local Model Setup Script
Downloads all necessary models for local-only operation without API keys
"""

set -e

echo "=========================================="
echo "Local AI Model Setup"
echo "=========================================="
echo ""
echo "This script downloads all necessary models for local operation"
echo "No API keys needed!"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Ollama is installed
echo -e "${BLUE}Checking Ollama installation...${NC}"
if ! command -v ollama &> /dev/null; then
    echo -e "${YELLOW}⚠ Ollama not found!${NC}"
    echo "Please install Ollama from: https://ollama.ai"
    echo "After installation, run: ollama serve"
    exit 1
fi
echo -e "${GREEN}✓ Ollama found${NC}"
echo ""

# Start Ollama in background if not running
echo -e "${BLUE}Checking if Ollama is running...${NC}"
if ! pgrep -f "ollama serve" > /dev/null; then
    echo -e "${YELLOW}Starting Ollama...${NC}"
    ollama serve > /tmp/ollama.log 2>&1 &
    sleep 5
else
    echo -e "${GREEN}✓ Ollama is already running${NC}"
fi
echo ""

# Function to download model
download_model() {
    local model_name=$1
    local model_display=$2
    
    echo -e "${BLUE}Downloading ${model_display}...${NC}"
    if ollama pull "$model_name"; then
        echo -e "${GREEN}✓ ${model_display} downloaded${NC}"
    else
        echo -e "${YELLOW}⚠ Failed to download ${model_display}${NC}"
    fi
    echo ""
}

# Download LLM models
echo -e "${BLUE}=== Downloading LLM Models ===${NC}"
echo ""
download_model "qwen:7b" "Qwen 7B (Fast, accurate)"
download_model "mistral:latest" "Mistral (Fast, 7B)"

# Download embedding model (sentence-transformers will auto-download from HuggingFace)
echo -e "${BLUE}=== Embedding Models ===${NC}"
echo ""
echo "Embedding models will be downloaded automatically on first use:"
echo "  • all-MiniLM-L6-v2 (lightweight, 22MB, 384-dim)"
echo "  • BGE-small reranker (lightweight, accurate)"
echo ""

# Create .env file if it doesn't exist
ENV_FILE=".env"
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${BLUE}Creating .env file...${NC}"
    cat > "$ENV_FILE" << 'EOF'
# Local Model Configuration (No API Keys Needed!)

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_LLM_MODEL=qwen:7b

# Embedding Model (local - no API key needed)
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Reranker Model (local - no API key needed)
RERANKER_MODEL=BAAI/bge-reranker-small

# Database Configuration (if using vector/graph stores)
# Update these with your actual database credentials
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=ai_memory
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
EOF
    echo -e "${GREEN}✓ .env file created${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi
echo ""

# Download Python dependencies
echo -e "${BLUE}=== Updating Python Dependencies ===${NC}"
echo ""
if command -v pip &> /dev/null; then
    echo "Installing Python requirements..."
    pip install -r requirements.txt --quiet
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${YELLOW}⚠ pip not found - skipping Python dependencies${NC}"
fi
echo ""

echo -e "${GREEN}=========================================="
echo "✓ Setup Complete!"
echo "==========================================${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo "1. Ensure Ollama is running: ${YELLOW}ollama serve${NC}"
echo "2. Start the API: ${YELLOW}python -m uvicorn apps.api.main:app --reload${NC}"
echo ""
echo -e "${GREEN}Available models:${NC}"
echo "  • LLM: Qwen 7B (qwen:7b)"
echo "  • LLM: Mistral (mistral:latest)"
echo "  • Embeddings: all-MiniLM-L6-v2 (auto-downloaded)"
echo "  • Reranker: BAAI/bge-reranker-small (auto-downloaded)"
echo ""
echo -e "${YELLOW}All models run locally - NO API KEYS NEEDED!${NC}"
