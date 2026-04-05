@echo off
setlocal

:: Get the project directory
set "PROJECT_DIR=%~dp0"
cd /d "%PROJECT_DIR%"

echo 🚀 INITIALIZING INTERNAL IT ASSIST BOT...

:: 1. Detect Python
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ ERROR: Python not found in your system path.
    echo 🛠️ Please install Python 3.10+ and check 'Add to PATH' at the start.
    pause
    exit /b
)

:: 2. Launch Services (Master Script)
echo ⚙️  LAUNCHING CORE SERVICES AND BROWSER...
python run_full_app.py

if %errorlevel% neq 0 (
    echo ❌ System encountered a terminal error.
    pause
)

endlocal
