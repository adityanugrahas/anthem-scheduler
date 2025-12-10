@echo off
title Install Anthem Scheduler to Startup
echo ============================================
echo   Adding Anthem Scheduler to Windows Startup
echo ============================================
echo.

:: Get the current directory
set SCRIPT_DIR=%~dp0

:: Create a shortcut in the Startup folder
set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT_FILE=%STARTUP_FOLDER%\AnthemScheduler.bat

echo Creating startup entry...

:: Create a simple batch file in startup
echo @echo off > "%SHORTCUT_FILE%"
echo cd /d "%SCRIPT_DIR%" >> "%SHORTCUT_FILE%"
echo start "" pythonw anthem_scheduler.py >> "%SHORTCUT_FILE%"

echo.
echo ============================================
echo   SUCCESS!
echo ============================================
echo.
echo The Anthem Scheduler will now start automatically
echo when Windows starts.
echo.
echo Startup file created at:
echo   %SHORTCUT_FILE%
echo.
echo To remove from startup, delete the file above
echo or run: remove_from_startup.bat
echo.

pause
