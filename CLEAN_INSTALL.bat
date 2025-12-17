@echo off
echo ========================================
echo  ЧИСТАЯ УСТАНОВКА - Competitor Monitor
echo ========================================
echo.

REM ============================================
REM ШАГ 1: Очистка глобальных пакетов
REM ============================================
echo [1/5] Удаляем глобально установленные пакеты...
echo (это безопасно - удаляем только наши пакеты)
echo.

pip uninstall Flask Flask-CORS requests selenium webdriver-manager beautifulsoup4 lxml python-dotenv openai PyQt6 PyQt6-WebEngine PyInstaller aiohttp matplotlib Pillow -y

echo.
echo [OK] Глобальные пакеты удалены
echo.

REM ============================================
REM ШАГ 2: Backend окружение
REM ============================================
echo [2/5] Создаём Backend окружение (.venv)...
if exist .venv (
    echo Удаляем старое окружение...
    rmdir /s /q .venv
)
python -m venv .venv
call .venv\Scripts\activate.bat

echo Обновляем pip...
python -m pip install --upgrade pip setuptools wheel

echo Устанавливаем Backend зависимости...
pip install Flask==3.0.0 Flask-CORS==4.0.0
pip install requests==2.31.0
pip install openai==1.12.0
pip install selenium==4.15.2 webdriver-manager==4.0.1
pip install beautifulsoup4==4.12.2 lxml==4.9.3
pip install python-dotenv==1.0.0

echo Пробуем установить Pillow...
pip install Pillow >nul 2>&1
if errorlevel 1 (
    echo [!] Pillow не установился - анализ изображений будет недоступен
) else (
    echo [OK] Pillow установлен успешно
)

call .venv\Scripts\deactivate.bat
echo.
echo [OK] Backend окружение готово
echo.

REM ============================================
REM ШАГ 3: Desktop окружение
REM ============================================
echo [3/5] Создаём Desktop окружение (.venv-desktop)...
if exist .venv-desktop (
    echo Удаляем старое окружение...
    rmdir /s /q .venv-desktop
)
python -m venv .venv-desktop
call .venv-desktop\Scripts\activate.bat

echo Обновляем pip...
python -m pip install --upgrade pip setuptools wheel

echo Устанавливаем Desktop зависимости...
pip install PyQt6==6.6.1
pip install PyQt6-WebEngine==6.6.0
pip install requests==2.31.0
pip install matplotlib==3.8.2
pip install aiohttp==3.9.1
pip install python-dotenv==1.0.0
pip install PyInstaller

call .venv-desktop\Scripts\deactivate.bat
echo.
echo [OK] Desktop окружение готово
echo.

REM ============================================
REM ШАГ 4: Создаём .env файл
REM ============================================
echo [4/5] Проверяем .env файл...
if not exist .env (
    echo Создаём .env из шаблона...
    copy env.example .env
    echo.
    echo [!] ВАЖНО: Добавьте ваш OPENROUTER_API_KEY в .env файл!
    echo.
) else (
    echo [OK] .env уже существует
)

REM ============================================
REM ШАГ 5: Создаём структуру data/
REM ============================================
echo [5/5] Создаём папки для данных...
if not exist data mkdir data
if not exist data\screenshots mkdir data\screenshots
echo [OK] Структура данных готова
echo.

REM ============================================
REM ГОТОВО!
REM ============================================
echo.
echo ========================================
echo  УСТАНОВКА ЗАВЕРШЕНА!
echo ========================================
echo.
echo СЛЕДУЮЩИЕ ШАГИ:
echo.
echo 1. Откройте .env файл
echo 2. Добавьте ваш OPENROUTER_API_KEY
echo    (получите на https://openrouter.ai/)
echo.
echo 3. Запустите Backend:
echo    start_backend.bat
echo.
echo 4. Запустите Desktop (в новом окне):
echo    start_desktop_separate.bat
echo.
echo ========================================
echo.
echo Структура:
echo   .venv\          - Backend окружение
echo   .venv-desktop\  - Desktop окружение
echo   .env            - Конфигурация (добавьте API ключ!)
echo.
echo ========================================
pause

