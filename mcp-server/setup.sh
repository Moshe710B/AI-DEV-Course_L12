#!/bin/bash
# MCP Server - macOS/Linux Setup Script

echo "========================================"
echo "MCP Server - Setup"
echo "========================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "[1/5] Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "[2/5] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
    echo "Virtual environment created successfully!"
fi

# Activate virtual environment
echo ""
echo "[3/5] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "[4/5] Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

# Create directories
echo ""
echo "[5/5] Creating directories..."
mkdir -p Pri
mkdir -p logs

# Create .env file if it doesn't exist
echo ""
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ".env file created!"
else
    echo ".env file already exists."
fi

# Make run script executable
chmod +x run.sh

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "IMPORTANT: Before running the server"
echo "1. Download OAuth credentials from Google Cloud Console"
echo "2. Place client_secret_*.json in the Pri/ folder"
echo ""
echo "Then run:"
echo "  python3 main.py"
echo ""
echo "See QUICKSTART.md for detailed instructions"
echo ""
