"""Compact always-on-top mini player window."""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from app.icons import pixmap_from_cover
from app.metadata import format_ms


class MiniPlayer(QWidget):
    play_pause_requested = pyqtSignal()
    previous_requested = pyqtSignal()
    next_requested = pyqtSignal()
    restore_requested = pyqtSignal()
    seek_requested = pyqtSignal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Mini Player")
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.resize(360, 150)
        self._duration = 0
        self._seeking = False

        self.cover = QLabel()
        self.cover.setFixedSize(72, 72)
        self.cover.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover.setPixmap(pixmap_from_cover(None, 72))

        self.title = QLabel("Nothing playing")
        self.title.setObjectName("nowTitle")
        self.title.setStyleSheet("font-size: 15px;")
        self.artist = QLabel("")
        self.artist.setObjectName("nowArtist")

        self.prev_button = QPushButton("⏮")
        self.play_button = QPushButton("▶")
        self.play_button.setObjectName("playButton")
        self.next_button = QPushButton("⏭")
        self.restore_button = QPushButton("Full")

        self.seek = QSlider(Qt.Orientation.Horizontal)
        self.seek.setRange(0, 0)
        self.time_label = QLabel("0:00 / 0:00")
        self.time_label.setObjectName("statusHint")

        info = QVBoxLayout()
        info.addWidget(self.title)
        info.addWidget(self.artist)
        info.addStretch()

        top = QHBoxLayout()
        top.addWidget(self.cover)
        top.addLayout(info, 1)

        controls = QHBoxLayout()
        controls.addWidget(self.prev_button)
        controls.addWidget(self.play_button)
        controls.addWidget(self.next_button)
        controls.addStretch()
        controls.addWidget(self.restore_button)

        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.seek)
        layout.addWidget(self.time_label)
        layout.addLayout(controls)

        self.prev_button.clicked.connect(self.previous_requested.emit)
        self.play_button.clicked.connect(self.play_pause_requested.emit)
        self.next_button.clicked.connect(self.next_requested.emit)
        self.restore_button.clicked.connect(self.restore_requested.emit)
        self.seek.sliderPressed.connect(self._on_seek_pressed)
        self.seek.sliderReleased.connect(self._on_seek_released)

    def set_track(self, title: str, artist: str, cover_bytes: bytes | None) -> None:
        self.title.setText(title or "Nothing playing")
        self.artist.setText(artist)
        self.cover.setPixmap(pixmap_from_cover(cover_bytes, 72))

    def set_playing(self, playing: bool) -> None:
        self.play_button.setText("⏸" if playing else "▶")

    def set_position(self, position: int, duration: int) -> None:
        self._duration = max(0, duration)
        if not self._seeking:
            self.seek.setRange(0, self._duration)
            self.seek.setValue(max(0, position))
        self.time_label.setText(f"{format_ms(position)} / {format_ms(duration)}")

    def _on_seek_pressed(self) -> None:
        self._seeking = True

    def _on_seek_released(self) -> None:
        self._seeking = False
        self.seek_requested.emit(self.seek.value())
