"""Persistent player settings stored with QSettings."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QByteArray, QCoreApplication, QSettings, QStandardPaths

from app.constants import APP_ID, APP_NAME, DEFAULT_VOLUME, ORG_NAME
from app.playlist import RepeatMode


class SettingsStore:
    def __init__(self) -> None:
        self._settings = QSettings(ORG_NAME, APP_NAME)

    def volume(self) -> int:
        value = int(self._settings.value("volume", DEFAULT_VOLUME))
        return max(0, min(100, value))

    def set_volume(self, volume: int) -> None:
        self._settings.setValue("volume", max(0, min(100, int(volume))))

    def muted(self) -> bool:
        return self._as_bool(self._settings.value("muted", False))

    def set_muted(self, muted: bool) -> None:
        self._settings.setValue("muted", bool(muted))

    def shuffle(self) -> bool:
        return self._as_bool(self._settings.value("shuffle", False))

    def set_shuffle(self, enabled: bool) -> None:
        self._settings.setValue("shuffle", bool(enabled))

    def repeat(self) -> RepeatMode:
        raw = str(self._settings.value("repeat", RepeatMode.OFF.value))
        try:
            return RepeatMode(raw)
        except ValueError:
            return RepeatMode.OFF

    def set_repeat(self, mode: RepeatMode) -> None:
        self._settings.setValue("repeat", mode.value)

    def geometry(self) -> QByteArray | None:
        value = self._settings.value("geometry")
        if isinstance(value, QByteArray) and not value.isEmpty():
            return value
        if isinstance(value, (bytes, bytearray)):
            return QByteArray(value)
        return None

    def set_geometry(self, geometry: QByteArray) -> None:
        self._settings.setValue("geometry", geometry)

    def mini_player(self) -> bool:
        return self._as_bool(self._settings.value("mini_player", False))

    def set_mini_player(self, enabled: bool) -> None:
        self._settings.setValue("mini_player", bool(enabled))

    def last_playlist_path(self) -> Path:
        if QCoreApplication.instance() is not None:
            if not QCoreApplication.organizationName():
                QCoreApplication.setOrganizationName(ORG_NAME)
            if not QCoreApplication.applicationName():
                QCoreApplication.setApplicationName(APP_NAME)
        folder = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)
        path = Path(folder or ".") / APP_ID
        path.mkdir(parents=True, exist_ok=True)
        return path / "last_playlist.m3u"

    def last_playlist_file(self) -> str:
        return str(self._settings.value("last_playlist_file", "") or "")

    def set_last_playlist_file(self, path: str) -> None:
        self._settings.setValue("last_playlist_file", path)

    def sync(self) -> None:
        self._settings.sync()

    @staticmethod
    def _as_bool(value: object) -> bool:
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in {"1", "true", "yes", "on"}
