# 🇮🇩 Anthem Scheduler - Kantor Imigrasi Karawang

A simple Windows 11 program to automatically play anthems at scheduled times.

## 📋 Schedule

| Time | Anthem |
|------|--------|
| **10:00 AM** | Indonesia Raya (Indonesia National Anthem) |
| **13:00 PM** | Mars Imigrasi (Ministry of Immigration Anthem) |

## 🚀 Quick Start

### 1. Add Your Audio Files

Place your audio files in the `audio` folder:
```
anthem-scheduler/
├── audio/
│   ├── indonesia_raya.mp3      ← Indonesia National Anthem
│   └── mars_imigrasi.mp3       ← Mars Imigrasi
```

**Supported formats:** `.mp3`, `.wav`, `.ogg`

### 2. Run the Scheduler

**Option A:** Double-click `start_scheduler.bat`

**Option B:** Run from command line:
```cmd
python anthem_scheduler.py
```

### 3. (Optional) Auto-Start with Windows

Run `install_service.bat` to add the scheduler to Windows startup.

To remove from startup, run `remove_from_startup.bat`.

## 📁 Files

| File | Description |
|------|-------------|
| `anthem_scheduler.py` | Main Python scheduler program |
| `start_scheduler.bat` | Easy launcher for the scheduler |
| `install_service.bat` | Add to Windows startup |
| `remove_from_startup.bat` | Remove from Windows startup |
| `audio/` | Folder for your audio files |

## ⚙️ Requirements

- **Windows 11** (or Windows 10)
- **Python 3.8+** ([Download](https://www.python.org/downloads/))
- **pygame** (for MP3 support - auto-installed)

## 🔧 Customization

To change the schedule or add more anthems, edit `anthem_scheduler.py`:

```python
SCHEDULE = {
    "10:00": {
        "name": "Indonesia Anthem (Indonesia Raya)",
        "file": "indonesia_raya.mp3"
    },
    "13:00": {
        "name": "Ministry of Immigration Anthem (Mars Imigrasi)",
        "file": "mars_imigrasi.mp3"
    },
    # Add more times here...
    "08:00": {
        "name": "Morning Anthem",
        "file": "morning.mp3"
    }
}
```

## 🔊 Test Audio

To test if audio is working:
```cmd
python anthem_scheduler.py --test
```

## ❓ Troubleshooting

**No sound?**
- Make sure audio files are in the `audio` folder
- Check that your speakers/headphones are connected
- Run `python anthem_scheduler.py --test` to test audio

**MP3 not playing?**
- Install pygame: `pip install pygame`
- Or use .wav files instead

**Scheduler not starting with Windows?**
- Run `install_service.bat` as Administrator

---

Made for **Kantor Imigrasi Kelas I Non TPI Karawang** 🇮🇩
