"""Playlist manager: tracks, shuffle, repeat, and M3U save/load."""

from __future__ import annotations

import random
from dataclasses import dataclass, field, replace
from enum import Enum
from pathlib import Path
from urllib.parse import unquote, urlparse

from app.constants import PLAYLIST_EXTENSIONS, SUPPORTED_EXTENSIONS
from app.metadata import TrackMetadata, format_duration, is_supported_audio, read_metadata


class RepeatMode(str, Enum):
    OFF = "off"
    ONE = "one"
    ALL = "all"

    def next_mode(self) -> "RepeatMode":
        order = (RepeatMode.OFF, RepeatMode.ALL, RepeatMode.ONE)
        return order[(order.index(self) + 1) % len(order)]


@dataclass
class Track:
    path: str
    title: str = ""
    artist: str = ""
    album: str = ""
    duration: float = 0.0
    missing: bool = False
    metadata_loaded: bool = False
    error: str | None = None
    cover_bytes: bytes | None = field(default=None, repr=False)

    @property
    def display_title(self) -> str:
        return self.title or Path(self.path).stem or Path(self.path).name

    @property
    def duration_text(self) -> str:
        if not self.metadata_loaded and self.duration <= 0:
            return "--:--"
        if self.duration <= 0:
            return "--:--"
        return format_duration(self.duration)

    def apply_metadata(self, metadata: TrackMetadata) -> None:
        self.title = metadata.title
        self.artist = metadata.artist
        self.album = metadata.album
        self.duration = metadata.duration
        self.missing = metadata.missing
        self.error = metadata.error
        self.cover_bytes = metadata.cover_bytes
        self.metadata_loaded = True

    def refresh_existence(self) -> None:
        exists = Path(self.path).is_file()
        self.missing = not exists
        if self.missing and not self.error:
            self.error = "File not found"


def collect_audio_files(root: str | Path) -> list[str]:
    """Return supported audio files under *root*, including nested folders."""
    start = Path(root)
    found: list[str] = []
    if start.is_file():
        if is_supported_audio(start):
            found.append(str(start.resolve()))
        return found
    if not start.is_dir():
        return found
    try:
        for path in sorted(start.rglob("*")):
            try:
                if path.is_file() and is_supported_audio(path):
                    found.append(str(path.resolve()))
            except OSError:
                continue
    except OSError:
        return found
    return found


def collect_paths(paths: list[str | Path]) -> list[str]:
    collected: list[str] = []
    seen: set[str] = set()
    for raw in paths:
        path = Path(raw)
        candidates: list[str]
        if path.is_dir():
            candidates = collect_audio_files(path)
        elif path.suffix.lower() in PLAYLIST_EXTENSIONS:
            candidates = [str(path.resolve())]
        elif is_supported_audio(path):
            try:
                candidates = [str(path.resolve())]
            except OSError:
                candidates = [str(path)]
        else:
            candidates = []
        for item in candidates:
            if item not in seen:
                seen.add(item)
                collected.append(item)
    return collected


def _decode_m3u_line(line: str) -> str:
    text = line.strip()
    if text.lower().startswith("file:"):
        parsed = urlparse(text)
        decoded = unquote(parsed.path)
        if decoded.startswith("/") and len(decoded) > 2 and decoded[2] == ":":
            decoded = decoded[1:]
        return decoded
    return text


class PlaylistManager:
    def __init__(self) -> None:
        self.tracks: list[Track] = []
        self.current_index: int = -1
        self.shuffle: bool = False
        self.repeat: RepeatMode = RepeatMode.OFF
        self._order: list[int] = []
        self._rng = random.Random()

    def __len__(self) -> int:
        return len(self.tracks)

    @property
    def current_track(self) -> Track | None:
        if 0 <= self.current_index < len(self.tracks):
            return self.tracks[self.current_index]
        return None

    def clear(self) -> None:
        self.tracks.clear()
        self.current_index = -1
        self._order.clear()

    def add_track(self, path: str | Path, load_metadata: bool = False) -> Track:
        file_path = Path(path)
        try:
            resolved = str(file_path.resolve())
        except OSError:
            resolved = str(file_path)
        track = Track(path=resolved, title=file_path.stem)
        track.refresh_existence()
        if load_metadata:
            track.apply_metadata(read_metadata(resolved, include_cover=False))
        self.tracks.append(track)
        self._rebuild_order(keep_current=True)
        return track

    def add_paths(self, paths: list[str | Path], load_metadata: bool = False) -> list[int]:
        added: list[int] = []
        for path in paths:
            suffix = Path(path).suffix.lower()
            if suffix in PLAYLIST_EXTENSIONS:
                continue
            if not is_supported_audio(path) and Path(path).exists():
                continue
            self.add_track(path, load_metadata=load_metadata)
            added.append(len(self.tracks) - 1)
        return added

    def remove_indices(self, indices: list[int]) -> None:
        unique = sorted({i for i in indices if 0 <= i < len(self.tracks)}, reverse=True)
        if not unique:
            return
        current_path = self.current_track.path if self.current_track else None
        for index in unique:
            del self.tracks[index]
        if not self.tracks:
            self.current_index = -1
            self._order.clear()
            return
        if current_path:
            for i, track in enumerate(self.tracks):
                if track.path == current_path:
                    self.current_index = i
                    break
            else:
                self.current_index = min(self.current_index, len(self.tracks) - 1)
        elif self.current_index >= len(self.tracks):
            self.current_index = len(self.tracks) - 1
        self._rebuild_order(keep_current=True)

    def set_current(self, index: int) -> Track | None:
        if 0 <= index < len(self.tracks):
            self.current_index = index
            if index not in self._order:
                self._rebuild_order(keep_current=True)
            return self.tracks[index]
        return None

    def set_shuffle(self, enabled: bool) -> None:
        self.shuffle = enabled
        self._rebuild_order(keep_current=True)

    def set_repeat(self, mode: RepeatMode) -> None:
        self.repeat = mode

    def cycle_repeat(self) -> RepeatMode:
        self.repeat = self.repeat.next_mode()
        return self.repeat

    def find_index_by_path(self, path: str) -> int:
        target = str(Path(path))
        for i, track in enumerate(self.tracks):
            if track.path == path or track.path == target:
                return i
        return -1

    def apply_metadata(self, path: str, metadata: TrackMetadata) -> int:
        index = self.find_index_by_path(path)
        if index < 0:
            try:
                resolved = str(Path(path).resolve())
            except OSError:
                resolved = path
            index = self.find_index_by_path(resolved)
        if index >= 0:
            self.tracks[index].apply_metadata(metadata)
        return index

    def matches_filter(self, track: Track, query: str) -> bool:
        needle = query.strip().lower()
        if not needle:
            return True
        haystack = " ".join(
            [
                track.display_title,
                track.artist,
                track.album,
                Path(track.path).name,
            ]
        ).lower()
        return needle in haystack

    def filtered_indices(self, query: str) -> list[int]:
        return [i for i, track in enumerate(self.tracks) if self.matches_filter(track, query)]

    def next_index(self, *, autoplay: bool = False) -> int | None:
        if not self.tracks:
            return None
        if autoplay and self.repeat == RepeatMode.ONE and self.current_index >= 0:
            return self.current_index
        if self.current_index < 0:
            return self._order[0] if self._order else 0
        position = self._order_position(self.current_index)
        if position < 0:
            return self._order[0] if self._order else 0
        if position + 1 < len(self._order):
            return self._order[position + 1]
        if self.repeat == RepeatMode.ALL:
            return self._order[0]
        return None

    def previous_index(self) -> int | None:
        if not self.tracks:
            return None
        if self.current_index < 0:
            return self._order[0] if self._order else 0
        position = self._order_position(self.current_index)
        if position > 0:
            return self._order[position - 1]
        if self.repeat == RepeatMode.ALL and self._order:
            return self._order[-1]
        return self.current_index

    def save_m3u(self, playlist_path: str | Path) -> None:
        target = Path(playlist_path)
        lines = ["#EXTM3U"]
        for track in self.tracks:
            duration = int(track.duration) if track.duration > 0 else -1
            label_parts = [part for part in (track.artist, track.display_title) if part]
            label = " - ".join(label_parts) if label_parts else Path(track.path).name
            lines.append(f"#EXTINF:{duration},{label}")
            lines.append(track.path)
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def load_m3u(self, playlist_path: str | Path, load_metadata: bool = False) -> int:
        source = Path(playlist_path)
        text = source.read_text(encoding="utf-8", errors="replace")
        base = source.parent
        pending_title = ""
        added = 0
        self.clear()
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("#EXTINF:"):
                pending_title = line.split(",", 1)[1].strip() if "," in line else ""
                continue
            if line.startswith("#"):
                continue
            decoded = _decode_m3u_line(line)
            candidate = Path(decoded)
            if not candidate.is_absolute():
                candidate = (base / candidate)
            track = self.add_track(candidate, load_metadata=load_metadata)
            if pending_title and not track.metadata_loaded:
                if " - " in pending_title and not track.artist:
                    artist, title = pending_title.split(" - ", 1)
                    track.artist = artist.strip()
                    track.title = title.strip() or track.title
                else:
                    track.title = pending_title
            pending_title = ""
            added += 1
        return added

    def snapshot_tracks(self) -> list[Track]:
        return [replace(track, cover_bytes=None) for track in self.tracks]

    def _order_position(self, index: int) -> int:
        try:
            return self._order.index(index)
        except ValueError:
            return -1

    def _rebuild_order(self, keep_current: bool) -> None:
        indices = list(range(len(self.tracks)))
        if not self.shuffle:
            self._order = indices
            return
        current = self.current_index if keep_current else -1
        remaining = [i for i in indices if i != current]
        self._rng.shuffle(remaining)
        if 0 <= current < len(self.tracks):
            self._order = [current, *remaining]
        else:
            self._order = remaining
