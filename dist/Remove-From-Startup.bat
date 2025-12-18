@echo off
title Remove Anthem Scheduler from Startup
echo ============================================
echo   Removing Anthem Scheduler from Startup
echo ============================================
echo.

set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT_FILE=%STARTUP_FOLDER%\Start_AnthemScheduler.bat

if exist "%SHORTCUT_FILE%" (
    del "%SHORTCUT_FILE%"
    echo Successfully removed startup entry.
) else (
    echo Startup entry not found. It may have already been removed.
)

echo.
pause
