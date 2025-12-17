@echo off
echo ========================================
echo  Competitor Monitor - Desktop Startup
echo  (Separate Environment)
echo ========================================
echo.

REM Check if desktop virtual environment exists
if not exist ".venv-desktop\Scripts\activate.bat" (
    echo [ERROR] Desktop virtual environment not found!
    echo Please run: python -m venv .venv-desktop
    echo Then install: pip install PyQt6 requests matplotlib aiohttp python-dotenv
    pause
    exit /b 1
)

REM Activate desktop virtual environment
call .venv-desktop\Scripts\activate.bat

REM Check if backend is running
echo Checking backend connection...
python -c "import requests; requests.get('http://127.0.0.1:5000/api/health', timeout=2)" 2>nul
if errorlevel 1 (
    echo.
    echo [WARNING] Backend not responding!
    echo Make sure backend is running in separate terminal:
    echo   start_backend.bat
    echo.
    timeout /t 3 >nul
)

REM Start desktop app
echo Starting desktop application...
echo.
python desktop/main.py

pause

