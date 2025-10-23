#!/bin/bash
# Gmail Assistant Agent - macOS/Linux Launch Script

echo "Starting Gmail Assistant Agent..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run setup first:"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment and run agent
source venv/bin/activate
python main.py

# Deactivate when done
deactivate
