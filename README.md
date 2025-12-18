# 🇮🇩 Anthem Scheduler Pro - Kantor Imigrasi Karawang

A comprehensive Windows 11 application for automatic official anthem playback with a modern GUI.

## ✨ Features

- **Modern Dashboard**: High-visibility clock and "Next Anthem" indicator.
- **Dynamic Scheduler**: Add, edit, or delete anthems and schedule times directly from the GUI.
- **Audio Testing**: Test each anthem instantly with the "🔊 TEST" button.
- **Playback Logs**: View a history of all scheduled events and tests.
- **Volume Control**: Adjust master volume directly within the app.
- **System Tray**: Minimize to tray to keep the scheduler running in the background.
- **Auto-Start**: Opt-in to start the scheduler automatically when the app opens.

## 🚀 Getting Started

### 1. Installation

Ensure you have Python 3.8+ installed. Then install the required dependencies:

```cmd
pip install pygame pystray pillow
```

### 2. Run the App

Double-click `start_scheduler.bat` or run:

```cmd
python anthem_scheduler.py
```

### 3. Add to Windows Startup

Run `install_service.bat` to have the scheduler start automatically when you log into Windows.

## 📁 Project Structure

- `anthem_scheduler.py`: The heart of the application.
- `config.json`: Stores your schedules, logs, and settings.
- `audio/`: Directory for audio files (MP3, WAV, OGG).

## 🔧 Technical Details

- **Audio Engine**: Powered by `pygame.mixer` for high-quality MP3 playback.
- **GUI**: Custom-built using Python `Tkinter` with a modern "Slate" theme.
- **Background Task**: Multi-threaded scheduler ensures timely playback without freezing the UI.

---

Made for **Kantor Imigrasi Kelas I Non TPI Karawang** 🇮🇩
