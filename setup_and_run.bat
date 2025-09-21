@echo off
title Terabox Downloader Bot Setup & Run
echo 🔹 Starting setup for Terabox Downloader Bot...
echo.

REM Navigate to bot folder
cd /d "%~dp0"

REM Delete old virtual environment if exists
if exist venv (
    echo 🔹 Removing old virtual environment...
    rmdir /s /q venv
)

REM Create new virtual environment
echo 🔹 Creating new virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔹 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo 🔹 Upgrading pip...
python -m pip install --upgrade pip --no-cache-dir

REM Install MoviePy + dependencies
echo 🔹 Installing required packages...
python -m pip install --no-cache-dir moviepy imageio[ffmpeg] telethon requests

REM Verify MoviePy installation
echo 🔹 Verifying MoviePy installation...
python -c "import moviepy.editor as m; print('✅ moviepy.editor works')"

REM Run the bot
echo.
echo 🔹 Running Terabox Downloader Bot...
python bot.py

pause
