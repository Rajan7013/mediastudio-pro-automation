@echo off
title MediaGrabber Pro - Local Server
color 0A
cd /d "%~dp0server"

echo =========================================================
echo       MediaGrabber Pro - Local Companion Server
echo =========================================================
echo.
echo [*] Checking Python environment...
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo [!] ERROR: Python is not installed or not found in system PATH.
    echo Please install Python 3.10+ from python.org and try again.
    pause
    exit /b
)

echo [*] Starting Server on http://127.0.0.1:8765 ...
echo [*] Keep this window open while downloading videos!
echo =========================================================
echo.

python server.py

pause
