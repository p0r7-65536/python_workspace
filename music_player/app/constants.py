"""Shared constants for the music player."""

from __future__ import annotations

APP_NAME = "Music Player"
ORG_NAME = "PythonLearning"
APP_ID = "music-player"

SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".flac", ".ogg"}
PLAYLIST_EXTENSIONS = {".m3u", ".m3u8"}

SEEK_STEP_MS = 5_000
VOLUME_STEP = 5
DEFAULT_VOLUME = 80
PREVIOUS_RESTART_MS = 3_000
