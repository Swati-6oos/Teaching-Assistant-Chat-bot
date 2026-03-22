@echo off
REM Teaching Assistant Chatbot - Windows Startup Script

echo.
echo ========================================
echo 🎓 Teaching Assistant Chatbot
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

echo ✓ Python found

REM Install dependencies
echo.
echo 📦 Installing dependencies...
pip install flask flask-cors --quiet

if errorlevel 1 (
    echo ❌ Failed to install dependencies
    pause
    exit /b 1
)

echo ✓ Dependencies installed

REM Start Flask app
echo.
echo 🚀 Starting Teaching Assistant...
echo.
echo 📍 App will be available at: http://127.0.0.1:5000
echo.
echo 💡 Tip: First startup may take 1-2 minutes to download embedding models
echo.

python app.py

if errorlevel 1 (
    echo.
    echo ❌ Error starting Flask app
    pause
    exit /b 1
)

pause
