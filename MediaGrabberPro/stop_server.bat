@echo off
title Stop MediaGrabber Pro Server
color 0C

echo [*] Finding MediaGrabber Pro background server on port 8765...
set FOUND=0
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8765 ^| findstr LISTENING') do (
    taskkill /F /PID %%a >nul 2>&1
    set FOUND=1
    echo [*] Stopped background server process (PID: %%a).
)

if "%FOUND%"=="0" (
    echo [*] Server is not currently running.
) else (
    echo [SUCCESS] MediaGrabber Pro server has been stopped.
)

timeout /t 2 >nul
