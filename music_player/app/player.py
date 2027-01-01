"""Playback engine wrapping Qt QMediaPlayer."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QObject, QUrl, pyqtSignal
from PyQt6.QtMultimedia import QAudioOutput, QMediaPlayer


class AudioPlayer(QObject):
    position_changed = pyqtSignal(int)
    duration_changed = pyqtSignal(int)
    playback_state_changed = pyqtSignal(object)
    media_status_changed = pyqtSignal(object)
    track_finished = pyqtSignal()
    error_occurred = pyqtSignal(str)
    volume_changed = pyqtSignal(int)
    muted_changed = pyqtSignal(bool)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._player = QMediaPlayer(self)
        self._audio = QAudioOutput(self)
        self._player.setAudioOutput(self._audio)
        self._current_path = ""
        self._volume = 80
        self._muted = False

        self._player.positionChanged.connect(self.position_changed.emit)
        self._player.durationChanged.connect(self.duration_changed.emit)
        self._player.playbackStateChanged.connect(self.playback_state_changed.emit)
        self._player.mediaStatusChanged.connect(self._on_media_status)
        self._player.errorOccurred.connect(self._on_error)

        self.set_volume(self._volume)

    @property
    def current_path(self) -> str:
        return self._current_path

    @property
    def volume(self) -> int:
        return self._volume

    @property
    def muted(self) -> bool:
        return self._muted

    def is_playing(self) -> bool:
        return self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    def is_paused(self) -> bool:
        return self._player.playbackState() == QMediaPlayer.PlaybackState.PausedState

    def position(self) -> int:
        return int(self._player.position())

    def duration(self) -> int:
        return int(self._player.duration())

    def load_and_play(self, path: str) -> bool:
        file_path = Path(path)
        if not file_path.is_file():
            self._current_path = str(file_path)
            self.error_occurred.emit(f"File not found: {file_path.name}")
            return False
        self._current_path = str(file_path.resolve())
        self._player.setSource(QUrl.fromLocalFile(self._current_path))
        self._player.play()
        return True

    def play(self) -> None:
        if self._player.source().isEmpty() and self._current_path:
            self.load_and_play(self._current_path)
            return
        self._player.play()

    def pause(self) -> None:
        self._player.pause()

    def stop(self) -> None:
        self._player.stop()
        self._player.setPosition(0)

    def toggle_play_pause(self) -> None:
        if self.is_playing():
            self.pause()
        else:
            self.play()

    def seek(self, position_ms: int) -> None:
        duration = self.duration()
        target = max(0, int(position_ms))
        if duration > 0:
            target = min(target, duration)
        self._player.setPosition(target)

    def seek_by(self, delta_ms: int) -> None:
        self.seek(self.position() + int(delta_ms))

    def set_volume(self, volume: int) -> None:
        self._volume = max(0, min(100, int(volume)))
        self._audio.setVolume(self._volume / 100.0)
        self.volume_changed.emit(self._volume)

    def set_muted(self, muted: bool) -> None:
        self._muted = bool(muted)
        self._audio.setMuted(self._muted)
        self.muted_changed.emit(self._muted)

    def toggle_mute(self) -> None:
        self.set_muted(not self._muted)

    def _on_media_status(self, status: QMediaPlayer.MediaStatus) -> None:
        self.media_status_changed.emit(status)
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.track_finished.emit()

    def _on_error(self, error: QMediaPlayer.Error, message: str = "") -> None:
        if error == QMediaPlayer.Error.NoError:
            return
        detail = message or self._player.errorString() or error.name
        name = Path(self._current_path).name if self._current_path else "track"
        self.error_occurred.emit(f"Could not play {name}: {detail}")
