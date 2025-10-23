@echo off
REM Gmail Assistant Agent - Windows Setup Script

echo ========================================
echo Gmail Assistant Agent - Setup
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

echo [1/4] Checking Python version...
python --version

REM Create virtual environment
echo.
echo [2/4] Creating virtual environment...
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
echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo [4/4] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Create .env file if it doesn't exist
echo.
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo .env file created! You can edit it to customize settings.
) else (
    echo .env file already exists.
)

REM Create logs directory
if not exist "logs\" (
    mkdir logs
    echo Created logs directory.
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo   1. Ensure MCP server is running on localhost:8000
echo   2. Run: python main.py
echo   or
echo   2. Run: run.bat
echo.
echo For help, see README.md or QUICKSTART.md
echo.
pause
