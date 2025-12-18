@echo off
title Install Anthem Scheduler to Startup
echo ============================================
echo   Adding Anthem Scheduler to Windows Startup
echo ============================================
echo.

:: Get the current directory of THIS script (which is where the EXE is)
set SCRIPT_DIR=%~dp0
:: Remove trailing slash
set SCRIPT_DIR=%SCRIPT_DIR:~0,-1%

set EXE_PATH=%SCRIPT_DIR%\AnthemScheduler.exe

if not exist "%EXE_PATH%" (
    echo ERROR: AnthemScheduler.exe not found!
    echo Please make sure this file is in the same folder as the executable.
    pause
    exit /b
)

:: Create a shortcut in the Startup folder
set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
set SHORTCUT_FILE=%STARTUP_FOLDER%\Start_AnthemScheduler.bat

echo Creating startup entry...
echo Target: %EXE_PATH%

:: Create a simple batch file in startup
echo @echo off > "%SHORTCUT_FILE%"
echo start "" "%EXE_PATH%" >> "%SHORTCUT_FILE%"

echo.
echo ============================================
echo   SUCCESS!
echo ============================================
echo.
echo The Anthem Scheduler will now start automatically
echo when Windows starts.
echo.
echo NOTE: If you move this folder,%SHORTCUT_FILE% will break.
echo Please re-run this installer if you move the application.
echo.
pause
