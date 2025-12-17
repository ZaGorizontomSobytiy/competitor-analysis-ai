@echo off
echo ========================================
echo  Competitor Monitor - Installation
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.10 or higher
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv .venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/4] Activating virtual environment...
call .venv\Scripts\activate.bat

echo [3/4] Installing backend dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install backend dependencies
    pause
    exit /b 1
)

echo [4/4] Installing desktop dependencies...
pip install -r requirements-desktop.txt
if errorlevel 1 (
    echo [ERROR] Failed to install desktop dependencies
    pause
    exit /b 1
)

REM Create .env file
if not exist ".env" (
    echo.
    echo Creating .env file from template...
    copy env.example .env
)

echo.
echo ========================================
echo  Installation Complete!
echo ========================================
echo.
echo NEXT STEPS:
echo 1. Edit .env file and add your OPENROUTER_API_KEY
echo    Get key from: https://openrouter.ai/
echo.
echo 2. Start backend: start_backend.bat
echo.
echo 3. Start desktop: start_desktop.bat
echo.
echo For more info, read README.md or QUICKSTART.md
echo ========================================
echo.

pause

