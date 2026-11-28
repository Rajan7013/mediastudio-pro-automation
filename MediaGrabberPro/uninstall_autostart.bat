@echo off
title Uninstall MediaGrabber Pro Auto-Start
color 0E

echo =========================================================
echo    MediaGrabber Pro - Disable Auto-Start
echo =========================================================
echo.

set "TARGET_VBS=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\MediaGrabberPro_AutoStart.vbs"

if exist "%TARGET_VBS%" (
    del /f /q "%TARGET_VBS%"
    echo [*] Removed auto-start entry from Windows Startup.
) else (
    echo [*] Auto-start entry was not found.
)

echo [*] Stopping background server...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8765 ^| findstr LISTENING') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo [SUCCESS] Auto-start disabled and server stopped.
pause
