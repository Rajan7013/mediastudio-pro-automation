@echo off
title Install MediaGrabber Pro Auto-Start
color 0A

echo =========================================================
echo    MediaGrabber Pro - Enable Automatic Background Start
echo =========================================================
echo.
echo [*] Configuring automatic silent background service...

set "STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "TARGET_VBS=%STARTUP_FOLDER%\MediaGrabberPro_AutoStart.vbs"

(
echo Set WshShell = CreateObject("WScript.Shell"^)
echo WshShell.CurrentDirectory = "C:\Users\rajan\Downloads\Clipping\MediaGrabberPro\server"
echo WshShell.Run """C:\Users\rajan\AppData\Local\Programs\Python\Python313\pythonw.exe"" ""C:\Users\rajan\Downloads\Clipping\MediaGrabberPro\server\server.py""", 0, False
) > "%TARGET_VBS%"

echo [*] Created Startup launcher at:
echo     %TARGET_VBS%
echo.
echo [*] Starting MediaGrabber Pro server in background now...
wscript.exe "%TARGET_VBS%"

timeout /t 2 >nul

echo.
echo =========================================================
echo [SUCCESS] MediaGrabber Pro is now running silently!
echo It will now AUTOMATICALLY start whenever your PC turns on
echo or you log into Windows, just like IDM.
echo You never need to manually start it again!
echo =========================================================
pause
