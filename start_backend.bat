@echo off
echo ========================================
echo  Competitor Monitor - Backend Startup
echo ========================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run: python -m venv .venv
    echo Then: .venv\Scripts\activate
    echo Then: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if .env exists
if not exist ".env" (
    echo [WARNING] .env file not found!
    echo Creating from env.example...
    copy env.example .env
    echo.
    echo IMPORTANT: Edit .env and add your OPENROUTER_API_KEY
    echo Get key from: https://openrouter.ai/
    echo.
    pause
)

REM Start backend
echo Starting backend API...
echo.
python backend/app.py

pause

