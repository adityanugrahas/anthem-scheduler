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

:: Check and install pygame if needed
pip show pygame >nul 2>&1
if errorlevel 1 (
    echo Installing pygame for audio support...
    pip install pygame
)

:: Run the scheduler
cd /d "%~dp0"
python anthem_scheduler.py

pause
