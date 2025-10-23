#!/bin/bash
# Gmail Assistant Agent - macOS/Linux Setup Script

echo "========================================"
echo "Gmail Assistant Agent - Setup"
echo "========================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "[1/4] Checking Python version..."
python3 --version

# Create virtual environment
echo ""
echo "[2/4] Creating virtual environment..."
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
echo "[3/4] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "[4/4] Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

# Create .env file if it doesn't exist
echo ""
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ".env file created! You can edit it to customize settings."
else
    echo ".env file already exists."
fi

# Create logs directory
if [ ! -d "logs" ]; then
    mkdir logs
    echo "Created logs directory."
fi

# Make run script executable
chmod +x run.sh

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Ensure MCP server is running on localhost:8000"
echo "  2. Run: python3 main.py"
echo "  or"
echo "  2. Run: ./run.sh"
echo ""
echo "For help, see README.md or QUICKSTART.md"
echo ""
