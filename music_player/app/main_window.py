"""Main window: playlist, now-playing panel, controls, tray, and mini player."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QEvent, Qt, QTimer
from PyQt6.QtGui import QAction, QCloseEvent, QDragEnterEvent, QDropEvent, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QSlider,
    QSplitter,
    QStatusBar,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.constants import APP_NAME, ORG_NAME, SEEK_STEP_MS, VOLUME_STEP
from app.icons import make_app_icon, pixmap_from_cover
from app.metadata import format_ms
from app.mini_player import MiniPlayer
from app.player import AudioPlayer
from app.playlist import PlaylistManager, RepeatMode
from app.settings import SettingsStore
from app.theme import DARK_STYLESHEET
from app.tray import TrayController
from app.workers import FolderScanWorker, MetadataWorker


AUDIO_FILTER = "Audio files (*.mp3 *.wav *.flac *.ogg);;All files (*.*)"
PLAYLIST_FILTER = "Playlists (*.m3u *.m3u8);;All files (*.*)"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1120, 720)
        self.setAcceptDrops(True)

        self.settings = SettingsStore()
        self.playlist = PlaylistManager()
        self.player = AudioPlayer(self)
        self.app_icon = make_app_icon()
        self.setWindowIcon(self.app_icon)

        self._scan_generation = 0
        self._meta_generation = 0
        self._scan_worker: FolderScanWorker | None = None
        self._meta_worker: MetadataWorker | None = None
        self._seeking = False
        self._failed_paths: set[str] = set()
        self._quitting = False
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(self._save_last_playlist)

        self._build_ui()
        self._build_menu()
        self._build_shortcuts()
        self._connect_player()
        self._restore_settings()
        self._setup_tray()
        self._setup_mini_player()
        self._restore_last_playlist()

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(12, 12, 12, 0)
        outer.setSpacing(12)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search title, artist, album, or file name")
        self.search_box.textChanged.connect(self._apply_filter)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Title", "Artist", "Album", "Duration"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._show_table_menu)
        self.table.doubleClicked.connect(self._play_selected_row)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        left_layout.addWidget(self.search_box)
        left_layout.addWidget(self.table, 1)

        now_panel = QFrame()
        now_panel.setObjectName("nowPanel")
        now_layout = QVBoxLayout(now_panel)
        now_layout.setContentsMargins(24, 24, 24, 24)
        self.cover_label = QLabel()
        self.cover_label.setObjectName("coverLabel")
        self.cover_label.setFixedSize(280, 280)
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover_label.setPixmap(pixmap_from_cover(None, 280))
        self.now_title = QLabel("Nothing playing")
        self.now_title.setObjectName("nowTitle")
        self.now_title.setWordWrap(True)
        self.now_artist = QLabel("Open files or a folder to begin")
        self.now_artist.setObjectName("nowArtist")
        self.now_album = QLabel("")
        self.now_album.setObjectName("nowAlbum")
        self.now_path = QLabel("")
        self.now_path.setObjectName("nowPath")
        self.now_path.setWordWrap(True)
        now_layout.addWidget(self.cover_label, 0, Qt.AlignmentFlag.AlignHCenter)
        now_layout.addSpacing(16)
        now_layout.addWidget(self.now_title)
        now_layout.addWidget(self.now_artist)
        now_layout.addWidget(self.now_album)
        now_layout.addWidget(self.now_path)
        now_layout.addStretch()

        splitter.addWidget(left)
        splitter.addWidget(now_panel)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        outer.addWidget(splitter, 1)

        control = QFrame()
        control.setObjectName("controlBar")
        control_layout = QVBoxLayout(control)
        control_layout.setContentsMargins(12, 10, 12, 10)

        seek_row = QHBoxLayout()
        self.current_time = QLabel("0:00")
        self.total_time = QLabel("0:00")
        self.seek_slider = QSlider(Qt.Orientation.Horizontal)
        self.seek_slider.setRange(0, 0)
        seek_row.addWidget(self.current_time)
        seek_row.addWidget(self.seek_slider, 1)
        seek_row.addWidget(self.total_time)

        buttons = QHBoxLayout()
        self.prev_button = QPushButton("Previous")
        self.play_button = QPushButton("Play")
        self.play_button.setObjectName("playButton")
        self.stop_button = QPushButton("Stop")
        self.next_button = QPushButton("Next")
        self.shuffle_button = QPushButton("Shuffle")
        self.shuffle_button.setCheckable(True)
        self.repeat_button = QPushButton("Repeat: Off")
        self.mute_button = QPushButton("Mute")
        self.mute_button.setCheckable(True)
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setFixedWidth(120)
        self.mini_button = QPushButton("Mini player")

        for widget in (
            self.prev_button,
            self.play_button,
            self.stop_button,
            self.next_button,
            self.shuffle_button,
            self.repeat_button,
        ):
            buttons.addWidget(widget)
        buttons.addStretch()
        buttons.addWidget(self.mute_button)
        buttons.addWidget(self.volume_slider)
        buttons.addWidget(self.mini_button)

        control_layout.addLayout(seek_row)
        control_layout.addLayout(buttons)
        outer.addWidget(control)

        status = QStatusBar()
        self.setStatusBar(status)
        self.status_label = QLabel("Ready")
        status.addWidget(self.status_label, 1)

        self.prev_button.clicked.connect(self.play_previous)
        self.play_button.clicked.connect(self.toggle_play_pause)
        self.stop_button.clicked.connect(self.stop_playback)
        self.next_button.clicked.connect(self.play_next)
        self.shuffle_button.toggled.connect(self._on_shuffle_toggled)
        self.repeat_button.clicked.connect(self._cycle_repeat)
        self.mute_button.toggled.connect(self._on_mute_toggled)
        self.volume_slider.valueChanged.connect(self._on_volume_changed)
        self.mini_button.clicked.connect(self.toggle_mini_player)
        self.seek_slider.sliderPressed.connect(self._on_seek_pressed)
        self.seek_slider.sliderReleased.connect(self._on_seek_released)
        self.seek_slider.sliderMoved.connect(self._on_seek_moved)

    def _build_menu(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        open_files = QAction("Open files...", self)
        open_files.setShortcut(QKeySequence.StandardKey.Open)
        open_files.triggered.connect(self.open_files)
        open_folder = QAction("Open folder...", self)
        open_folder.setShortcut("Ctrl+Shift+O")
        open_folder.triggered.connect(self.open_folder)
        load_playlist = QAction("Load playlist...", self)
        load_playlist.setShortcut("Ctrl+L")
        load_playlist.triggered.connect(self.load_playlist_dialog)
        save_playlist = QAction("Save playlist...", self)
        save_playlist.setShortcut(QKeySequence.StandardKey.Save)
        save_playlist.triggered.connect(self.save_playlist_dialog)
        quit_action = QAction("Quit", self)
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.quit_app)
        file_menu.addAction(open_files)
        file_menu.addAction(open_folder)
        file_menu.addSeparator()
        file_menu.addAction(load_playlist)
        file_menu.addAction(save_playlist)
        file_menu.addSeparator()
        file_menu.addAction(quit_action)

        playback = self.menuBar().addMenu("&Playback")
        play_action = QAction("Play / Pause", self)
        play_action.triggered.connect(self.toggle_play_pause)
        stop_action = QAction("Stop", self)
        stop_action.triggered.connect(self.stop_playback)
        next_action = QAction("Next", self)
        next_action.triggered.connect(self.play_next)
        prev_action = QAction("Previous", self)
        prev_action.triggered.connect(self.play_previous)
        playback.addAction(play_action)
        playback.addAction(stop_action)
        playback.addAction(next_action)
        playback.addAction(prev_action)

        view = self.menuBar().addMenu("&View")
        mini_action = QAction("Mini player", self)
        mini_action.triggered.connect(self.toggle_mini_player)
        view.addAction(mini_action)

    def _build_shortcuts(self) -> None:
        QShortcut(QKeySequence(Qt.Key.Key_Space), self, self._space_pressed)
        QShortcut(QKeySequence(Qt.Key.Key_Left), self, lambda: self._seek_shortcut(-SEEK_STEP_MS))
        QShortcut(QKeySequence(Qt.Key.Key_Right), self, lambda: self._seek_shortcut(SEEK_STEP_MS))
        QShortcut(QKeySequence(Qt.Key.Key_Up), self, lambda: self._volume_shortcut(VOLUME_STEP))
        QShortcut(QKeySequence(Qt.Key.Key_Down), self, lambda: self._volume_shortcut(-VOLUME_STEP))

    def _connect_player(self) -> None:
        self.player.position_changed.connect(self._on_position_changed)
        self.player.duration_changed.connect(self._on_duration_changed)
        self.player.playback_state_changed.connect(self._on_playback_state)
        self.player.track_finished.connect(self._on_track_finished)
        self.player.error_occurred.connect(self._on_player_error)

    def _setup_tray(self) -> None:
        self.tray = TrayController(self, self.app_icon)
        self.tray.show_action.triggered.connect(self._restore_from_tray)
        self.tray.play_action.triggered.connect(self.toggle_play_pause)
        self.tray.prev_action.triggered.connect(self.play_previous)
        self.tray.next_action.triggered.connect(self.play_next)
        self.tray.quit_action.triggered.connect(self.quit_app)
        self.tray.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _setup_mini_player(self) -> None:
        self.mini_player = MiniPlayer()
        self.mini_player.setStyleSheet(DARK_STYLESHEET)
        self.mini_player.setWindowIcon(self.app_icon)
        self.mini_player.play_pause_requested.connect(self.toggle_play_pause)
        self.mini_player.previous_requested.connect(self.play_previous)
        self.mini_player.next_requested.connect(self.play_next)
        self.mini_player.restore_requested.connect(self._leave_mini_player)
        self.mini_player.seek_requested.connect(self.player.seek)

    def _restore_settings(self) -> None:
        geometry = self.settings.geometry()
        if geometry is not None:
            self.restoreGeometry(geometry)
        volume = self.settings.volume()
        self.volume_slider.blockSignals(True)
        self.volume_slider.setValue(volume)
        self.volume_slider.blockSignals(False)
        self.player.set_volume(volume)
        muted = self.settings.muted()
        self.mute_button.blockSignals(True)
        self.mute_button.setChecked(muted)
        self.mute_button.blockSignals(False)
        self.player.set_muted(muted)
        self.mute_button.setText("Unmute" if muted else "Mute")
        shuffle = self.settings.shuffle()
        self.playlist.set_shuffle(shuffle)
        self.shuffle_button.blockSignals(True)
        self.shuffle_button.setChecked(shuffle)
        self.shuffle_button.blockSignals(False)
        repeat = self.settings.repeat()
        self.playlist.set_repeat(repeat)
        self._update_repeat_button()

    def _restore_last_playlist(self) -> None:
        path = self.settings.last_playlist_path()
        if path.is_file():
            try:
                self.playlist.load_m3u(path, load_metadata=False)
                self._refresh_table()
                self._start_metadata_worker([track.path for track in self.playlist.tracks])
                self._set_status(f"Restored last playlist ({len(self.playlist)} tracks)")
            except Exception as exc:
                self._set_status(f"Could not restore last playlist: {exc}")
        if self.settings.mini_player():
            self.toggle_mini_player()

    def open_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(self, "Open audio files", "", AUDIO_FILTER)
        if files:
            self.add_paths(files, autoplay=len(self.playlist) == 0)

    def open_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Open music folder")
        if folder:
            self.add_paths([folder], autoplay=len(self.playlist) == 0)

    def load_playlist_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Load playlist", "", PLAYLIST_FILTER)
        if path:
            self.load_playlist_file(path)

    def save_playlist_dialog(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Save playlist", "playlist.m3u", PLAYLIST_FILTER)
        if path:
            if not path.lower().endswith((".m3u", ".m3u8")):
                path += ".m3u"
            try:
                self.playlist.save_m3u(path)
                self.settings.set_last_playlist_file(path)
                self._set_status(f"Saved playlist to {path}")
            except OSError as exc:
                QMessageBox.warning(self, APP_NAME, f"Could not save playlist:\n{exc}")

    def load_playlist_file(self, path: str) -> None:
        try:
            count = self.playlist.load_m3u(path, load_metadata=False)
        except OSError as exc:
            QMessageBox.warning(self, APP_NAME, f"Could not load playlist:\n{exc}")
            return
        self.settings.set_last_playlist_file(path)
        self._failed_paths.clear()
        self._refresh_table()
        self._start_metadata_worker([track.path for track in self.playlist.tracks])
        self._schedule_save()
        self._set_status(f"Loaded {count} tracks from playlist")
        if self.playlist.tracks:
            self.play_index(0)

    def add_paths(self, paths: list[str], autoplay: bool = False) -> None:
        playlists = [p for p in paths if Path(p).suffix.lower() in {".m3u", ".m3u8"}]
        others = [p for p in paths if p not in playlists]
        if playlists and not others:
            self.load_playlist_file(playlists[0])
            return
        self._scan_generation += 1
        generation = self._scan_generation
        if self._scan_worker is not None:
            self._scan_worker.cancel()
        worker = FolderScanWorker(generation, others, self)
        worker.progress.connect(self._set_status)
        worker.finished_ok.connect(lambda gen, found: self._on_scan_finished(gen, found, autoplay))
        worker.failed.connect(self._on_scan_failed)
        self._scan_worker = worker
        self._set_status("Scanning files...")
        worker.start()

    def play_index(self, index: int) -> None:
        track = self.playlist.set_current(index)
        if track is None:
            return
        track.refresh_existence()
        self._update_now_playing()
        self._highlight_current_row()
        if track.missing:
            self._set_status(f"Missing file: {Path(track.path).name}")
            self._skip_unplayable(track.path)
            return
        started = self.player.load_and_play(track.path)
        if started:
            self._failed_paths.discard(track.path)
            self._set_status(f"Playing {track.display_title}")

    def toggle_play_pause(self) -> None:
        if self.playlist.current_track is None:
            if self.playlist.tracks:
                self.play_index(0)
            return
        if self.player.current_path != self.playlist.current_track.path and not self.player.is_playing():
            self.play_index(self.playlist.current_index)
            return
        self.player.toggle_play_pause()

    def stop_playback(self) -> None:
        self.player.stop()
        self._set_status("Stopped")

    def play_next(self) -> None:
        index = self.playlist.next_index(autoplay=False)
        if index is None:
            self.player.stop()
            self._set_status("End of playlist")
            return
        self.play_index(index)

    def play_previous(self) -> None:
        from app.constants import PREVIOUS_RESTART_MS

        if self.player.position() > PREVIOUS_RESTART_MS:
            self.player.seek(0)
            return
        index = self.playlist.previous_index()
        if index is None:
            return
        self.play_index(index)

    def toggle_mini_player(self) -> None:
        if self.mini_player.isVisible():
            self._leave_mini_player()
            return
        self._update_now_playing()
        self.mini_player.set_playing(self.player.is_playing())
        self.mini_player.show()
        self.hide()
        self.settings.set_mini_player(True)

    def quit_app(self) -> None:
        self._quitting = True
        self.close()
        QApplication.instance().quit()

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent) -> None:
        paths = []
        for url in event.mimeData().urls():
            local = url.toLocalFile()
            if local:
                paths.append(local)
        if paths:
            self.add_paths(paths, autoplay=len(self.playlist) == 0)
            event.acceptProposedAction()

    def closeEvent(self, event: QCloseEvent) -> None:
        if not self._quitting and self.tray.available() and self.tray.tray.isVisible():
            event.ignore()
            self.hide()
            self.tray.notify(APP_NAME, "Still running in the system tray.")
            return
        self._persist_and_stop()
        event.accept()

    def changeEvent(self, event: QEvent) -> None:
        super().changeEvent(event)

    def _on_scan_finished(self, generation: int, found: list[str], autoplay: bool) -> None:
        if generation != self._scan_generation:
            return
        playlists = [item[len("playlist::") :] for item in found if item.startswith("playlist::")]
        audio = [item for item in found if not item.startswith("playlist::")]
        if playlists and not audio:
            self.load_playlist_file(playlists[0])
            return
        was_empty = len(self.playlist) == 0
        added = self.playlist.add_paths(audio, load_metadata=False)
        self._refresh_table()
        self._start_metadata_worker([self.playlist.tracks[i].path for i in added])
        self._schedule_save()
        self._set_status(f"Added {len(added)} track(s)")
        if autoplay and was_empty and self.playlist.tracks:
            self.play_index(0)

    def _on_scan_failed(self, generation: int, message: str) -> None:
        if generation != self._scan_generation:
            return
        self._set_status(f"Scan failed: {message}")

    def _start_metadata_worker(self, paths: list[str]) -> None:
        if not paths:
            return
        self._meta_generation += 1
        generation = self._meta_generation
        if self._meta_worker is not None:
            self._meta_worker.cancel()
        worker = MetadataWorker(generation, paths, self)
        worker.track_ready.connect(self._on_metadata_ready)
        worker.progress.connect(self._on_metadata_progress)
        worker.finished_ok.connect(self._on_metadata_finished)
        self._meta_worker = worker
        worker.start()

    def _on_metadata_ready(self, generation: int, path: str, metadata: object) -> None:
        if generation != self._meta_generation:
            return
        index = self.playlist.apply_metadata(path, metadata)  # type: ignore[arg-type]
        if index >= 0:
            self._update_table_row_for_index(index)
            if index == self.playlist.current_index:
                self._update_now_playing()

    def _on_metadata_progress(self, done: int, total: int) -> None:
        self._set_status(f"Reading tags {done}/{total}")

    def _on_metadata_finished(self, generation: int) -> None:
        if generation != self._meta_generation:
            return
        self._schedule_save()
        missing = sum(1 for track in self.playlist.tracks if track.missing)
        extra = f", {missing} missing" if missing else ""
        self._set_status(f"{len(self.playlist)} tracks in playlist{extra}")

    def _refresh_table(self) -> None:
        query = self.search_box.text()
        indices = self.playlist.filtered_indices(query)
        self.table.setRowCount(len(indices))
        for row, index in enumerate(indices):
            self._fill_row(row, index)
        self._highlight_current_row()

    def _fill_row(self, row: int, index: int) -> None:
        track = self.playlist.tracks[index]
        values = [
            track.display_title + ("  (missing)" if track.missing else ""),
            track.artist,
            track.album,
            track.duration_text,
        ]
        for column, value in enumerate(values):
            item = QTableWidgetItem(value)
            item.setData(Qt.ItemDataRole.UserRole, index)
            if track.missing or track.error:
                item.setForeground(Qt.GlobalColor.darkGray)
            self.table.setItem(row, column, item)

    def _update_table_row_for_index(self, index: int) -> None:
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item and item.data(Qt.ItemDataRole.UserRole) == index:
                self._fill_row(row, index)
                break

    def _apply_filter(self, _text: str) -> None:
        self._refresh_table()

    def _selected_playlist_indices(self) -> list[int]:
        indices: list[int] = []
        for item in self.table.selectedItems():
            if item.column() != 0:
                continue
            value = item.data(Qt.ItemDataRole.UserRole)
            if isinstance(value, int):
                indices.append(value)
        return indices

    def _play_selected_row(self) -> None:
        indices = self._selected_playlist_indices()
        if indices:
            self.play_index(indices[0])

    def _show_table_menu(self, position) -> None:
        menu = QMenu(self)
        play_action = menu.addAction("Play")
        remove_action = menu.addAction("Remove from playlist")
        open_action = menu.addAction("Open file location")
        menu.addSeparator()
        clear_action = menu.addAction("Clear playlist")
        chosen = menu.exec(self.table.viewport().mapToGlobal(position))
        indices = self._selected_playlist_indices()
        if chosen == play_action and indices:
            self.play_index(indices[0])
        elif chosen == remove_action and indices:
            self._remove_indices(indices)
        elif chosen == open_action and indices:
            self._open_file_location(self.playlist.tracks[indices[0]].path)
        elif chosen == clear_action:
            self.player.stop()
            self.playlist.clear()
            self._refresh_table()
            self._update_now_playing()
            self._schedule_save()

    def _remove_indices(self, indices: list[int]) -> None:
        current = self.playlist.current_index
        removing_current = current in indices
        self.playlist.remove_indices(indices)
        if removing_current:
            self.player.stop()
        self._refresh_table()
        self._update_now_playing()
        self._schedule_save()

    def _open_file_location(self, path: str) -> None:
        folder = str(Path(path).parent)
        try:
            if sys.platform == "win32":
                os.startfile(folder)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", folder])
            else:
                subprocess.Popen(["xdg-open", folder])
        except OSError as exc:
            self._set_status(f"Could not open folder: {exc}")

    def _highlight_current_row(self) -> None:
        current = self.playlist.current_index
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item and item.data(Qt.ItemDataRole.UserRole) == current:
                self.table.selectRow(row)
                break

    def _update_now_playing(self) -> None:
        track = self.playlist.current_track
        if track is None:
            self.now_title.setText("Nothing playing")
            self.now_artist.setText("Open files or a folder to begin")
            self.now_album.setText("")
            self.now_path.setText("")
            self.cover_label.setPixmap(pixmap_from_cover(None, 280))
            self.mini_player.set_track("Nothing playing", "", None)
            return
        self.now_title.setText(track.display_title)
        self.now_artist.setText(track.artist or "Unknown artist")
        self.now_album.setText(track.album or "Unknown album")
        missing = "  •  missing" if track.missing else ""
        self.now_path.setText(track.path + missing)
        self.cover_label.setPixmap(pixmap_from_cover(track.cover_bytes, 280))
        self.mini_player.set_track(track.display_title, track.artist, track.cover_bytes)
        self.setWindowTitle(f"{track.display_title} — {APP_NAME}")

    def _on_position_changed(self, position: int) -> None:
        duration = self.player.duration()
        if not self._seeking:
            self.seek_slider.setValue(position)
        self.current_time.setText(format_ms(position))
        self.mini_player.set_position(position, duration)

    def _on_duration_changed(self, duration: int) -> None:
        self.seek_slider.setRange(0, max(0, duration))
        self.total_time.setText(format_ms(duration))
        self.mini_player.set_position(self.player.position(), duration)

    def _on_playback_state(self, _state: object) -> None:
        playing = self.player.is_playing()
        self.play_button.setText("Pause" if playing else "Play")
        self.mini_player.set_playing(playing)

    def _on_track_finished(self) -> None:
        index = self.playlist.next_index(autoplay=True)
        if index is None:
            self.player.stop()
            self._set_status("Playlist finished")
            return
        self.play_index(index)

    def _on_player_error(self, message: str) -> None:
        self._set_status(message)
        path = self.player.current_path
        if path:
            self._skip_unplayable(path)

    def _skip_unplayable(self, path: str) -> None:
        if path in self._failed_paths:
            return
        self._failed_paths.add(path)
        if len(self._failed_paths) >= max(1, len(self.playlist)):
            self._set_status("No playable tracks in the playlist")
            return
        QTimer.singleShot(0, self.play_next)

    def _on_seek_pressed(self) -> None:
        self._seeking = True

    def _on_seek_moved(self, value: int) -> None:
        self.current_time.setText(format_ms(value))

    def _on_seek_released(self) -> None:
        self._seeking = False
        self.player.seek(self.seek_slider.value())

    def _on_volume_changed(self, value: int) -> None:
        self.player.set_volume(value)
        self.settings.set_volume(value)

    def _on_mute_toggled(self, muted: bool) -> None:
        self.player.set_muted(muted)
        self.mute_button.setText("Unmute" if muted else "Mute")
        self.settings.set_muted(muted)

    def _nudge_volume(self, delta: int) -> None:
        self.volume_slider.setValue(self.volume_slider.value() + delta)

    def _on_shuffle_toggled(self, enabled: bool) -> None:
        self.playlist.set_shuffle(enabled)
        self.settings.set_shuffle(enabled)
        self._set_status("Shuffle on" if enabled else "Shuffle off")

    def _cycle_repeat(self) -> None:
        mode = self.playlist.cycle_repeat()
        self.settings.set_repeat(mode)
        self._update_repeat_button()

    def _update_repeat_button(self) -> None:
        labels = {
            RepeatMode.OFF: "Repeat: Off",
            RepeatMode.ONE: "Repeat: One",
            RepeatMode.ALL: "Repeat: All",
        }
        self.repeat_button.setText(labels[self.playlist.repeat])

    def _space_pressed(self) -> None:
        if self.search_box.hasFocus():
            self.search_box.insert(" ")
            return
        self.toggle_play_pause()

    def _seek_shortcut(self, delta_ms: int) -> None:
        if self.search_box.hasFocus():
            return
        self.player.seek_by(delta_ms)

    def _volume_shortcut(self, delta: int) -> None:
        if self.search_box.hasFocus():
            return
        self._nudge_volume(delta)

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._restore_from_tray()

    def _restore_from_tray(self) -> None:
        self.mini_player.hide()
        self.settings.set_mini_player(False)
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _leave_mini_player(self) -> None:
        self.mini_player.hide()
        self.settings.set_mini_player(False)
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _schedule_save(self) -> None:
        self._save_timer.start(400)

    def _save_last_playlist(self) -> None:
        try:
            self.playlist.save_m3u(self.settings.last_playlist_path())
        except OSError:
            pass

    def _persist_and_stop(self) -> None:
        self.settings.set_geometry(self.saveGeometry())
        self.settings.set_volume(self.volume_slider.value())
        self.settings.set_muted(self.mute_button.isChecked())
        self.settings.set_shuffle(self.shuffle_button.isChecked())
        self.settings.set_repeat(self.playlist.repeat)
        self.settings.set_mini_player(self.mini_player.isVisible())
        self._save_last_playlist()
        self.settings.sync()
        if self._scan_worker is not None:
            self._scan_worker.cancel()
        if self._meta_worker is not None:
            self._meta_worker.cancel()
        self.player.stop()
        self.mini_player.hide()
        self.tray.hide()

    def _set_status(self, message: str) -> None:
        self.status_label.setText(message)
        self.statusBar().showMessage(message, 4000)


def run() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(DARK_STYLESHEET)
    window = MainWindow()
    window.show()
    return app.exec()
