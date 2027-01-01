# Music Player

A modern Windows desktop music player written in Python with PyQt6. Playback uses `QMediaPlayer`. Tags and album art come from mutagen.

This app lives in `music_player/` so the rest of the repository’s learning demos stay unchanged.

## Python version

The user’s own computer was not connected to this project, so the Python install on that machine could not be checked.

This app was built and tested with **Python 3.12.3** (`python3 --version` on the Linux build VM). Run it with **your own Python 3** installation. Python 3.10 or newer is recommended. On Windows the usual commands are `python --version` and `python main.py`.

The VM used for this build is Linux. Windows playback, the system tray, packaging to `.exe`, and a real audio device still need a check on your Windows PC.

## Features

- Play, pause, stop, next, previous
- Seek bar with current time and total time
- Volume and mute
- MP3, WAV, FLAC, and OGG through Qt Multimedia
- Auto-play the next track when the current one finishes
- Open one file, many files, or a folder (recursive)
- Drag and drop files and folders
- Save and load `.m3u` playlists
- Title, artist, album, and duration from mutagen
- Default cover when a file has no album art
- Shuffle, and repeat off / one / all
- Search and filter the playlist
- Double-click to play, right-click context menu
- Dark theme, system tray controls, optional mini player
- Shortcuts: Space play/pause, Left/Right seek, Up/Down volume
- Remembers last volume, window size, and last playlist
- Folder scans and metadata reads run off the UI thread
- Missing or corrupted files are skipped without crashing

## Run on Windows

1. Install [Python 3](https://www.python.org/downloads/) and tick **Add python.exe to PATH**.
2. Open Command Prompt in this folder:

```bat
cd music_player
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

If `python` is not found, try `py -3` instead of `python`.

Qt Multimedia on Windows uses the FFmpeg backend that ships with recent PyQt6 wheels. If a format will not play, update PyQt6 and confirm the file is a real MP3, WAV, FLAC, or OGG.

## Run on Linux (development)

```bash
cd music_player
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Qt on Linux also needs a working display and the usual xcb libraries (`libxcb-cursor0`, `libxcb-icccm4`, `libxcb-keysyms1`).

## Tests

From `music_player/`:

```bash
python -m unittest tests.test_core
```

The tests create temporary WAV files, then delete them. They do not need committed audio.

## Package to an exe with PyInstaller

On Windows, from `music_player/` with the virtual environment active:

```bat
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --name MusicPlayer --collect-all PyQt6 --collect-all mutagen main.py
```

The executable is written to `dist\MusicPlayer\MusicPlayer.exe`. Keep the whole `dist\MusicPlayer` folder together; Qt plugins and the multimedia backend sit next to the exe.

A one-file build is possible with `--onefile`, but startup is slower and Qt multimedia plugins are easier to break. Prefer the folder build above.

Do not commit `build/`, `dist/`, or the generated `.exe`.

## Controls

| Action | Control |
| --- | --- |
| Play / pause | Play button or Space |
| Stop | Stop button |
| Next / previous | Buttons, tray menu |
| Seek | Seek bar, or Left / Right (5 seconds) |
| Volume | Slider, or Up / Down |
| Mute | Mute button |
| Open files | File → Open files, or drag and drop |
| Open folder | File → Open folder, or drop a folder |
| Mini player | Mini player button or View menu |
| Tray | Close the window to keep the player in the tray; Quit from the tray menu |

## Project layout

- `main.py` — entry point
- `app/player.py` — `QMediaPlayer` playback
- `app/playlist.py` — playlist, shuffle, repeat, M3U
- `app/metadata.py` — mutagen tags and covers
- `app/workers.py` — background folder scan and metadata
- `app/main_window.py` — main UI
- `app/mini_player.py` — compact player
- `app/tray.py` — system tray
- `app/settings.py` — saved volume, size, and last playlist
