@echo off
REM ========================================
REM Evacuation Route Backend - Quick Start
REM ========================================

echo.
echo ========================================
echo   EVACUATION ROUTE BACKEND
echo   Quick Start Script
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found!
    echo Please run setup first.
    pause
    exit /b 1
)

REM Activate virtual environment
echo [1/3] Activating virtual environment...
call venv\Scripts\activate.bat

REM Check Django installation
echo [2/3] Checking Django installation...
python -c "import django; print(f'Django {django.get_version()} installed')" 2>nul
if errorlevel 1 (
    echo [ERROR] Django not installed properly!
    echo Run: pip install -r requirements-dev.txt
    pause
    exit /b 1
)

REM Start development server
echo [3/3] Starting development server...
echo.
echo ========================================
echo   Server starting at:
echo   http://127.0.0.1:8000/
echo.
echo   Admin panel:
echo   http://127.0.0.1:8000/admin/
echo.
echo   Press CTRL+C to stop server
echo ========================================
echo.

python manage.py runserver

REM Keep window open if server stops
pause
