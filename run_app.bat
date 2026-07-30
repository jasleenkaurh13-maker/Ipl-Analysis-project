@echo off
:: Launcher for IPL Analytics Pro Desktop Application
:: Runs the application in the background using pythonw (no terminal console popup)

cd /d "%~dp0"
start "" pythonw main.py
exit
