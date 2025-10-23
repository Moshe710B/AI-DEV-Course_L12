#!/bin/bash
# MCP Server - macOS/Linux Run Script

echo "Starting MCP Server..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run setup.sh first"
    exit 1
fi

# Activate virtual environment and run server
source venv/bin/activate
python main.py

# Deactivate when done
deactivate
