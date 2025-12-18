@echo off
title Anthem Scheduler - Imigrasi Karawang
echo ============================================
echo   Anthem Scheduler - Starting...
echo ============================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

:: Check and install requirements if needed
echo Checking requirements...
pip install pygame pystray pillow --quiet

:: Run the scheduler
cd /d "%~dp0"
python anthem_scheduler.py

pause
