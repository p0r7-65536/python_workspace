"""Background workers that keep folder scans and metadata off the UI thread."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal

from app.constants import PLAYLIST_EXTENSIONS
from app.metadata import read_metadata
from app.playlist import collect_audio_files, collect_paths


class FolderScanWorker(QThread):
    progress = pyqtSignal(str)
    finished_ok = pyqtSignal(int, list)
    failed = pyqtSignal(int, str)

    def __init__(self, generation: int, paths: list[str], parent=None) -> None:
        super().__init__(parent)
        self.generation = generation
        self.paths = paths
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        try:
            audio_files: list[str] = []
            playlists: list[str] = []
            for raw in self.paths:
                if self._cancelled:
                    return
                path = Path(raw)
                self.progress.emit(f"Scanning {path.name}...")
                if path.suffix.lower() in PLAYLIST_EXTENSIONS and path.is_file():
                    playlists.append(str(path.resolve()))
                    continue
                if path.is_dir():
                    audio_files.extend(collect_audio_files(path))
                else:
                    audio_files.extend(collect_paths([path]))
            # Playlists are returned after audio files with a marker prefix the UI understands.
            payload = [f"playlist::{item}" for item in playlists] + audio_files
            if not self._cancelled:
                self.finished_ok.emit(self.generation, payload)
        except Exception as exc:
            if not self._cancelled:
                self.failed.emit(self.generation, str(exc))


class MetadataWorker(QThread):
    track_ready = pyqtSignal(int, str, object)
    progress = pyqtSignal(int, int)
    finished_ok = pyqtSignal(int)

    def __init__(self, generation: int, paths: list[str], parent=None) -> None:
        super().__init__(parent)
        self.generation = generation
        self.paths = paths
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        total = len(self.paths)
        for index, path in enumerate(self.paths, start=1):
            if self._cancelled:
                return
            metadata = read_metadata(path, include_cover=True)
            self.track_ready.emit(self.generation, path, metadata)
            self.progress.emit(index, total)
        if not self._cancelled:
            self.finished_ok.emit(self.generation)
