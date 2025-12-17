@echo off
echo ========================================
echo  Desktop Environment Installation
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.10 or higher
    pause
    exit /b 1
)

echo [1/3] Creating desktop virtual environment...
python -m venv .venv-desktop
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [2/3] Activating environment...
call .venv-desktop\Scripts\activate.bat

echo [3/3] Installing desktop dependencies...
python -m pip install --upgrade pip
pip install PyQt6==6.6.1
pip install PyQt6-WebEngine==6.6.0
pip install requests==2.31.0
pip install matplotlib==3.8.2
pip install aiohttp==3.9.1
pip install python-dotenv==1.0.0
pip install PyInstaller

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo ========================================
echo  Desktop Installation Complete!
echo ========================================
echo.
echo NEXT STEPS:
echo 1. Make sure backend is running: start_backend.bat
echo 2. Start desktop: start_desktop_separate.bat
echo.
echo ========================================
echo.

pause

