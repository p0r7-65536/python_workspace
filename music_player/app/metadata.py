"""Audio metadata and cover-art helpers built on mutagen."""

from __future__ import annotations

import base64
from dataclasses import dataclass
from pathlib import Path

from mutagen import File as MutagenFile
from mutagen.flac import FLAC, Picture
from mutagen.id3 import ID3
from mutagen.mp4 import MP4
from mutagen.oggvorbis import OggVorbis

from app.constants import SUPPORTED_EXTENSIONS


@dataclass
class TrackMetadata:
    path: str
    title: str
    artist: str
    album: str
    duration: float
    cover_bytes: bytes | None = None
    missing: bool = False
    error: str | None = None

    @property
    def display_title(self) -> str:
        return self.title or Path(self.path).stem


def is_supported_audio(path: str | Path) -> bool:
    return Path(path).suffix.lower() in SUPPORTED_EXTENSIONS


def format_duration(seconds: float | int | None) -> str:
    if seconds is None or seconds < 0:
        return "--:--"
    total = int(round(float(seconds)))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_ms(milliseconds: int | None) -> str:
    if milliseconds is None or milliseconds < 0:
        return "0:00"
    return format_duration(milliseconds / 1000.0)


def _first_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        if not value:
            return ""
        return _first_text(value[0])
    text = str(value).strip()
    return text


def _tag_value(tags: object, keys: tuple[str, ...]) -> str:
    if tags is None:
        return ""
    for key in keys:
        try:
            if hasattr(tags, "get"):
                value = tags.get(key)
            else:
                value = tags[key]  # type: ignore[index]
        except Exception:
            value = None
        text = _first_text(value)
        if text:
            return text
    return ""


def _cover_from_id3(path: Path) -> bytes | None:
    try:
        tags = ID3(path)
    except Exception:
        return None
    for frame in tags.values():
        if getattr(frame, "FrameID", "") == "APIC" and getattr(frame, "data", None):
            return bytes(frame.data)
    return None


def _cover_from_flac(audio: FLAC) -> bytes | None:
    if audio.pictures:
        return bytes(audio.pictures[0].data)
    return None


def _cover_from_ogg(audio: OggVorbis) -> bytes | None:
    pictures = []
    if "metadata_block_picture" in audio:
        pictures.extend(audio["metadata_block_picture"])
    if "coverart" in audio and audio["coverart"]:
        try:
            return base64.b64decode(audio["coverart"][0])
        except Exception:
            pass
    for encoded in pictures:
        try:
            picture = Picture(base64.b64decode(encoded))
            if picture.data:
                return bytes(picture.data)
        except Exception:
            continue
    return None


def _cover_from_mp4(audio: MP4) -> bytes | None:
    covers = audio.tags.get("covr") if audio.tags else None
    if covers:
        return bytes(covers[0])
    return None


def extract_cover(path: str | Path) -> bytes | None:
    file_path = Path(path)
    if not file_path.is_file():
        return None
    suffix = file_path.suffix.lower()
    try:
        if suffix == ".mp3":
            return _cover_from_id3(file_path)
        if suffix == ".wav":
            return _cover_from_id3(file_path)
        audio = MutagenFile(file_path)
        if audio is None:
            return None
        if isinstance(audio, FLAC):
            return _cover_from_flac(audio)
        if isinstance(audio, OggVorbis):
            return _cover_from_ogg(audio)
        if isinstance(audio, MP4):
            return _cover_from_mp4(audio)
        if getattr(audio, "pictures", None):
            pictures = audio.pictures
            if pictures:
                return bytes(pictures[0].data)
        tags = getattr(audio, "tags", None)
        if tags is not None and hasattr(tags, "getall"):
            frames = tags.getall("APIC")
            if frames and getattr(frames[0], "data", None):
                return bytes(frames[0].data)
    except Exception:
        return None
    return None


def read_metadata(path: str | Path, include_cover: bool = True) -> TrackMetadata:
    file_path = Path(path)
    resolved = str(file_path)
    fallback_title = file_path.stem or file_path.name

    if not file_path.exists():
        return TrackMetadata(
            path=resolved,
            title=fallback_title,
            artist="",
            album="",
            duration=0.0,
            missing=True,
            error="File not found",
        )

    if not file_path.is_file():
        return TrackMetadata(
            path=resolved,
            title=fallback_title,
            artist="",
            album="",
            duration=0.0,
            error="Not a file",
        )

    try:
        audio = MutagenFile(file_path, easy=True)
    except Exception as exc:
        return TrackMetadata(
            path=resolved,
            title=fallback_title,
            artist="",
            album="",
            duration=0.0,
            error=f"Unreadable audio: {exc}",
        )

    if audio is None:
        cover = extract_cover(file_path) if include_cover else None
        return TrackMetadata(
            path=resolved,
            title=fallback_title,
            artist="",
            album="",
            duration=0.0,
            cover_bytes=cover,
            error="Unsupported or corrupted audio",
        )

    duration = 0.0
    try:
        length = getattr(getattr(audio, "info", None), "length", 0.0) or 0.0
        duration = float(length)
    except Exception:
        duration = 0.0

    tags = audio.tags if getattr(audio, "tags", None) is not None else audio
    title = _tag_value(tags, ("title", "TITLE", "Title", "TIT2"))
    artist = _tag_value(tags, ("artist", "ARTIST", "Artist", "albumartist", "TPE1", "TPE2"))
    album = _tag_value(tags, ("album", "ALBUM", "Album", "TALB"))
    if not title or not artist or not album:
        raw = MutagenFile(file_path)
        raw_tags = getattr(raw, "tags", None) if raw is not None else None
        title = title or _tag_value(raw_tags, ("title", "TIT2"))
        artist = artist or _tag_value(raw_tags, ("artist", "TPE1", "TPE2"))
        album = album or _tag_value(raw_tags, ("album", "TALB"))

    cover = extract_cover(file_path) if include_cover else None
    return TrackMetadata(
        path=resolved,
        title=title or fallback_title,
        artist=artist,
        album=album,
        duration=duration,
        cover_bytes=cover,
    )
