"""Dark theme stylesheet for the music player."""

DARK_STYLESHEET = """
QWidget {
    background-color: #12141a;
    color: #e8eaf0;
    font-family: "Segoe UI", "Noto Sans", sans-serif;
    font-size: 13px;
}
QMainWindow, QDialog {
    background-color: #12141a;
}
QMenuBar {
    background-color: #161922;
    color: #e8eaf0;
    padding: 4px;
}
QMenuBar::item:selected {
    background-color: #2a3142;
    border-radius: 4px;
}
QMenu {
    background-color: #1b1f2a;
    border: 1px solid #2c3344;
    padding: 6px;
}
QMenu::item {
    padding: 6px 18px;
    border-radius: 4px;
}
QMenu::item:selected {
    background-color: #3d4f86;
}
QLineEdit {
    background-color: #1b1f2a;
    border: 1px solid #2c3344;
    border-radius: 8px;
    padding: 8px 10px;
    selection-background-color: #4c6fff;
}
QLineEdit:focus {
    border: 1px solid #6c8cff;
}
QTableWidget {
    background-color: #161922;
    alternate-background-color: #1a1e29;
    border: 1px solid #2c3344;
    border-radius: 10px;
    gridline-color: transparent;
    selection-background-color: #31406e;
    selection-color: #ffffff;
}
QTableWidget::item {
    padding: 6px;
}
QHeaderView::section {
    background-color: #1b1f2a;
    color: #9aa3b8;
    border: none;
    border-bottom: 1px solid #2c3344;
    padding: 8px;
    font-weight: 600;
}
QScrollBar:vertical {
    background: #161922;
    width: 10px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #3a4258;
    border-radius: 5px;
    min-height: 24px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QPushButton {
    background-color: #232838;
    color: #e8eaf0;
    border: 1px solid #32384a;
    border-radius: 8px;
    padding: 7px 12px;
}
QPushButton:hover {
    background-color: #2d3448;
}
QPushButton:pressed {
    background-color: #3a4560;
}
QPushButton:checked {
    background-color: #3d4f86;
    border-color: #6c8cff;
}
QPushButton#playButton {
    background-color: #5b7cfa;
    border: none;
    color: white;
    font-weight: 700;
    min-width: 84px;
    padding: 8px 16px;
}
QPushButton#playButton:hover {
    background-color: #6d8bff;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #2c3344;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #dce3ff;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}
QSlider::sub-page:horizontal {
    background: #6c8cff;
    border-radius: 3px;
}
QLabel#nowTitle {
    font-size: 22px;
    font-weight: 700;
}
QLabel#nowArtist {
    font-size: 15px;
    color: #b7c0d4;
}
QLabel#nowAlbum, QLabel#nowPath, QLabel#statusHint {
    color: #8b93a7;
}
QLabel#coverLabel {
    background-color: #1b1f2a;
    border: 1px solid #2c3344;
    border-radius: 16px;
}
QStatusBar {
    background-color: #161922;
    color: #9aa3b8;
}
QFrame#controlBar {
    background-color: #161922;
    border-top: 1px solid #2c3344;
}
QFrame#nowPanel {
    background-color: #161922;
    border: 1px solid #2c3344;
    border-radius: 16px;
}
QToolTip {
    background-color: #1b1f2a;
    color: #e8eaf0;
    border: 1px solid #2c3344;
}
"""
