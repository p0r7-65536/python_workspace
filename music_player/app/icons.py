"""Runtime-generated icons and the default album cover."""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPixmap


def _paint_note(painter: QPainter, rect: QRectF, color: QColor) -> None:
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(color)
    cx = rect.center().x()
    cy = rect.center().y()
    scale = min(rect.width(), rect.height()) / 120.0
    painter.drawEllipse(QPointF(cx - 18 * scale, cy + 18 * scale), 14 * scale, 10 * scale)
    painter.drawEllipse(QPointF(cx + 16 * scale, cy + 10 * scale), 14 * scale, 10 * scale)
    stem = QPainterPath()
    stem.addRect(QRectF(cx - 6 * scale, cy - 32 * scale, 6 * scale, 52 * scale))
    stem.addRect(QRectF(cx + 28 * scale, cy - 40 * scale, 6 * scale, 52 * scale))
    painter.drawPath(stem)
    beam = QPainterPath()
    beam.moveTo(cx - 6 * scale, cy - 32 * scale)
    beam.lineTo(cx + 34 * scale, cy - 40 * scale)
    beam.lineTo(cx + 34 * scale, cy - 28 * scale)
    beam.lineTo(cx - 6 * scale, cy - 20 * scale)
    beam.closeSubpath()
    painter.drawPath(beam)


def make_cover_pixmap(size: int = 280) -> QPixmap:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    gradient = QLinearGradient(0, 0, size, size)
    gradient.setColorAt(0.0, QColor("#2a3350"))
    gradient.setColorAt(1.0, QColor("#1a2030"))
    painter.setBrush(gradient)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(0, 0, size, size), 24, 24)
    _paint_note(painter, QRectF(0, 0, size, size), QColor("#8ea2ff"))
    painter.end()
    return pixmap


def make_app_icon(size: int = 64) -> QIcon:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor("#5b7cfa"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(QRectF(2, 2, size - 4, size - 4), 14, 14)
    _paint_note(painter, QRectF(0, 0, size, size), QColor("#ffffff"))
    painter.end()
    return QIcon(pixmap)


def pixmap_from_cover(cover_bytes: bytes | None, size: int = 280) -> QPixmap:
    if cover_bytes:
        pixmap = QPixmap()
        if pixmap.loadFromData(cover_bytes) and not pixmap.isNull():
            return pixmap.scaled(
                size,
                size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
    return make_cover_pixmap(size)
