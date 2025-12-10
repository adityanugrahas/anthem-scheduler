@echo off
title Remove Anthem Scheduler from Startup
echo ============================================
echo   Removing Anthem Scheduler from Startup
echo ============================================
echo.

set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT_FILE=%STARTUP_FOLDER%\AnthemScheduler.bat

if exist "%SHORTCUT_FILE%" (
    del "%SHORTCUT_FILE%"
    echo SUCCESS: Anthem Scheduler removed from startup.
) else (
    echo Anthem Scheduler was not found in startup.
)

echo.
pause
