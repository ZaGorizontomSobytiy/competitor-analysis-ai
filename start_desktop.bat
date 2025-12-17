@echo off
echo ========================================
echo  Competitor Monitor - Desktop Startup
echo ========================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv .venv
    echo Then: .venv\Scripts\activate
    echo Then: pip install -r requirements.txt
    echo Then: pip install -r requirements-desktop.txt
    pause
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if backend is running
echo Checking backend connection...
python -c "import requests; requests.get('http://127.0.0.1:5000/api/health', timeout=2)" 2>nul
if errorlevel 1 (
    echo.
    echo [WARNING] Backend not responding!
    echo Make sure backend is running: start_backend.bat
    echo.
    timeout /t 3 >nul
)

REM Start desktop app
echo Starting desktop application...
echo.
python desktop/main.py

pause

