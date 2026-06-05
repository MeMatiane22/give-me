# GIVE ME — YouTube Downloader

A clean, fast YouTube downloader for Windows with a modern GUI. Download videos and audio in multiple formats with a single click.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-blue?logo=windows)
![License](https://img.shields.io/badge/License-MIT-green)
![Version](https://img.shields.io/badge/Version-1.0-orange)

---

## Features

- **5 output formats** — MP3 (320 kbps), MP4, WAV, FLAC, MP4 1080p
- **Playlist support** — download entire YouTube playlists or single videos
- **Auto-setup** — downloads `yt-dlp.exe` and `ffmpeg.exe` automatically on first run
- **Download history** — tracks all downloads with date, title, format, and status
- **Dark / Light theme** — toggle with one click
- **System tray** — minimizes to tray, keeps running in the background
- **Auto-numbering** — files are numbered in order automatically
- **Real-time progress** — progress bar, download speed, and ETA displayed live
- **Log viewer** — full output log saved and viewable in-app
- **Settings** — custom `yt-dlp` and `ffmpeg` paths, auto-numbering toggle

---

## Screenshots

> *(Add screenshots here after first run)*

---

## Installation

### Option 1 — Run from source

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/give-me.git
cd give-me

# 2. Create virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run
python GIVE_ME.py
```

### Option 2 — Build .exe yourself

```bash
pip install pyinstaller
pyinstaller GIVE_ME.spec
```

The executable will appear in `dist/GIVE_ME.exe`.

### Option 3 — Download installer

Download `GIVE_ME_Setup_v1.0.exe` from [Releases](https://github.com/YOUR_USERNAME/give-me/releases) and run it.

---

## Requirements

| Requirement | Version |
|---|---|
| Python | 3.10 or higher |
| Windows | 10 or 11 |
| yt-dlp | Auto-downloaded on first run |
| ffmpeg | Auto-downloaded on first run |

**Python dependencies:**

```
yt-dlp
pystray
Pillow
```

Or install all at once:

```bash
pip install -r requirements.txt
```

---

## Usage

1. Paste a YouTube URL into the input field (or use the **Paste** button)
2. Select your desired format (MP3, MP4, WAV, etc.)
3. Choose a save folder
4. Click **Download**

If a playlist URL is detected, the app asks whether to download the full playlist or the current video only.

---

## Project Structure

```
give-me/
├── GIVE_ME.py          # Main application
├── GIVE_ME.spec        # PyInstaller build config
├── GIVE_ME_Setup.iss   # Inno Setup installer script
├── give_me.ico         # App icon
├── give_me_logo.png    # Logo / tray icon
├── requirements.txt    # Python dependencies
└── README.md
```

---

## Built With

- [Python](https://www.python.org/) + [Tkinter](https://docs.python.org/3/library/tkinter.html) — GUI
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — YouTube downloading engine
- [FFmpeg](https://ffmpeg.org/) — Audio/video conversion
- [pystray](https://github.com/moses-palmer/pystray) — System tray integration
- [Pillow](https://pillow.readthedocs.io/) — Image handling
- [Inno Setup](https://jrsoftware.org/isinfo.php) — Windows installer

---

## Author

**Givi Niazashvili**  
[GitHub](https://github.com/YOUR_USERNAME) · [LinkedIn](https://linkedin.com/in/YOUR_PROFILE)

---

## License

This project is licensed under the MIT License.  
`yt-dlp` and `FFmpeg` are subject to their own respective licenses.
