@echo off
REM MCP Server - Windows Setup Script

echo ========================================
echo MCP Server - Setup
echo ========================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo [1/5] Checking Python version...
python --version

REM Create virtual environment
echo.
echo [2/5] Creating virtual environment...
if exist "venv\" (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
)

REM Activate virtual environment
echo.
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo [4/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Create directories
echo.
echo [5/5] Creating directories...
if not exist "Pri\" mkdir Pri
if not exist "logs\" mkdir logs

REM Create .env file if it doesn't exist
echo.
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo .env file created!
) else (
    echo .env file already exists.
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo IMPORTANT: Before running the server
echo 1. Download OAuth credentials from Google Cloud Console
echo 2. Place client_secret_*.json in the Pri\ folder
echo.
echo Then run:
echo   python main.py
echo.
echo See QUICKSTART.md for detailed instructions
echo.
pause
