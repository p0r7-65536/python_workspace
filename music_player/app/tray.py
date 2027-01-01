"""System tray icon with basic playback controls."""

from __future__ import annotations

from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon, QWidget


class TrayController:
    def __init__(self, window: QWidget, icon: QIcon) -> None:
        self.window = window
        self.tray = QSystemTrayIcon(icon, window)
        self.tray.setToolTip("Music Player")

        menu = QMenu(window)
        self.show_action = QAction("Show player", window)
        self.play_action = QAction("Play / Pause", window)
        self.prev_action = QAction("Previous", window)
        self.next_action = QAction("Next", window)
        self.quit_action = QAction("Quit", window)

        menu.addAction(self.show_action)
        menu.addSeparator()
        menu.addAction(self.play_action)
        menu.addAction(self.prev_action)
        menu.addAction(self.next_action)
        menu.addSeparator()
        menu.addAction(self.quit_action)
        self.tray.setContextMenu(menu)

    def show(self) -> None:
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray.show()

    def hide(self) -> None:
        self.tray.hide()

    def available(self) -> bool:
        return QSystemTrayIcon.isSystemTrayAvailable()

    def notify(self, title: str, message: str) -> None:
        if self.tray.isVisible():
            self.tray.showMessage(title, message, QSystemTrayIcon.MessageIcon.Information, 2500)
