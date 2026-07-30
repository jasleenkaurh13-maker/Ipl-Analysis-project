@echo off
cd /d "%~dp0"
echo Starting IPL Analytics Pro in debug mode...
python main.py
if errorlevel 1 (
    echo.
    echo [ERROR] Application exited with error code %errorlevel%
)
pause
