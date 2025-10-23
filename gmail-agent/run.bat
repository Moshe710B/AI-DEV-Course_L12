@echo off
REM Gmail Assistant Agent - Windows Launch Script

echo Starting Gmail Assistant Agent...
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Error: Virtual environment not found!
    echo Please run setup first:
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate virtual environment and run agent
call venv\Scripts\activate.bat
python main.py

REM Deactivate when done
deactivate
