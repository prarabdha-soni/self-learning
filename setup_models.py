#!/usr/bin/env python3
"""
Local Model Setup Script (Python version)
Downloads all necessary models for local-only operation without API keys
"""

import os
import sys
import subprocess
import asyncio
import time
from pathlib import Path


class Colors:
    GREEN = '\033[0;32m'
    BLUE = '\033[0;34m'
    YELLOW = '\033[1;33m'
    RED = '\033[0;31m'
    NC = '\033[0m'


def print_header(text):
    print(f"\n{Colors.BLUE}{'=' * 50}{Colors.NC}")
    print(f"{Colors.BLUE}{text}{Colors.NC}")
    print(f"{Colors.BLUE}{'=' * 50}{Colors.NC}\n")


def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.NC}")


def print_info(text):
    print(f"{Colors.BLUE}ℹ {text}{Colors.NC}")


def print_warning(text):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.NC}")


def check_ollama():
    """Check if Ollama is installed"""
    try:
        result = subprocess.run(["which", "ollama"], capture_output=True)
        return result.returncode == 0
    except Exception:
        return False


def start_ollama():
    """Start Ollama service"""
    try:
        # Check if already running
        result = subprocess.run(
            ["pgrep", "-f", "ollama serve"],
            capture_output=True
        )
        if result.returncode == 0:
            print_success("Ollama is already running")
            return True
        
        print_info("Starting Ollama service...")
        subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(5)
        print_success("Ollama started")
        return True
    except Exception as e:
        print_warning(f"Could not start Ollama: {e}")
        return False


async def pull_model(model_name: str, display_name: str):
    """Pull a model using Ollama"""
    print_info(f"Downloading {display_name}...")
    try:
        result = subprocess.run(
            ["ollama", "pull", model_name],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        if result.returncode == 0:
            print_success(f"{display_name} downloaded")
            return True
        else:
            print_warning(f"Failed to download {display_name}")
            if result.stderr:
                print(f"  Error: {result.stderr[:100]}")
            return False
    except subprocess.TimeoutExpired:
        print_warning(f"Timeout downloading {display_name}")
        return False
    except Exception as e:
        print_warning(f"Error downloading {display_name}: {e}")
        return False


def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = ".env"
    if os.path.exists(env_file):
        print_success(".env file already exists")
        return
    
    print_info("Creating .env file...")
    env_content = """# Local Model Configuration (No API Keys Needed!)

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
"""
    
    with open(env_file, "w") as f:
        f.write(env_content)
    
    print_success(".env file created")


def install_dependencies():
    """Install Python dependencies"""
    if not os.path.exists("requirements.txt"):
        print_warning("requirements.txt not found")
        return False
    
    print_info("Installing Python dependencies...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"],
            check=True,
            timeout=300
        )
        print_success("Python dependencies installed")
        return True
    except subprocess.CalledProcessError:
        print_warning("Some dependencies failed to install")
        return False
    except Exception as e:
        print_warning(f"Error installing dependencies: {e}")
        return False


async def main():
    print(f"\n{Colors.GREEN}{'=' * 50}")
    print("Local AI Model Setup Script")
    print(f"{'=' * 50}{Colors.NC}\n")
    
    print("This script will:")
    print("  1. Check Ollama installation")
    print("  2. Download local LLM models (Qwen, Mistral)")
    print("  3. Setup embedding models (auto-downloaded on first use)")
    print("  4. Create configuration files")
    print("  5. Install Python dependencies")
    print("\n" + f"{Colors.YELLOW}No API keys needed - everything runs locally!{Colors.NC}\n")
    
    # Check Ollama
    print_header("Step 1: Checking Ollama")
    if not check_ollama():
        print_warning("Ollama not found!")
        print("\nPlease install Ollama from: https://ollama.ai")
        print("Then run: ollama serve")
        sys.exit(1)
    print_success("Ollama is installed")
    
    # Start Ollama
    print_header("Step 2: Starting Ollama Service")
    if not start_ollama():
        print_warning("Could not start Ollama service")
        print("Please ensure Ollama is running: ollama serve")
    
    # Download models
    print_header("Step 3: Downloading LLM Models")
    models = [
        ("qwen:7b", "Qwen 7B (Fast, accurate)"),
        ("mistral:latest", "Mistral (Fast, 7B)"),
    ]
    
    for model_name, display_name in models:
        await pull_model(model_name, display_name)
    
    # Info about embedding models
    print_header("Step 4: Embedding & Reranking Models")
    print("These models will be auto-downloaded on first use:")
    print(f"  {Colors.GREEN}✓{Colors.NC} all-MiniLM-L6-v2 (embeddings, 22MB)")
    print(f"  {Colors.GREEN}✓{Colors.NC} BAAI/bge-reranker-small (reranking, lightweight)")
    print("\nNo action needed for these - they'll download automatically!\n")
    
    # Create .env
    print_header("Step 5: Creating Configuration")
    create_env_file()
    
    # Install dependencies
    print_header("Step 6: Installing Python Dependencies")
    install_dependencies()
    
    # Success message
    print_header("Setup Complete!")
    
    print(f"{Colors.GREEN}Next steps:{Colors.NC}")
    print(f"  1. Ensure Ollama is running: {Colors.YELLOW}ollama serve{Colors.NC}")
    print(f"  2. Start the API: {Colors.YELLOW}python -m uvicorn apps.api.main:app --reload{Colors.NC}")
    print()
    
    print(f"{Colors.GREEN}Available models:{Colors.NC}")
    print(f"  {Colors.BLUE}LLM:{Colors.NC}")
    print(f"    • Qwen 7B (qwen:7b) - Fast and accurate")
    print(f"    • Mistral (mistral:latest) - Alternative option")
    print(f"  {Colors.BLUE}Embeddings:{Colors.NC}")
    print(f"    • all-MiniLM-L6-v2 (auto-download)")
    print(f"  {Colors.BLUE}Reranking:{Colors.NC}")
    print(f"    • BAAI/bge-reranker-small (auto-download)")
    print()
    
    print(f"{Colors.YELLOW}✨ All models run locally - NO API KEYS NEEDED!{Colors.NC}\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Setup cancelled by user{Colors.NC}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}Error: {e}{Colors.NC}")
        sys.exit(1)
