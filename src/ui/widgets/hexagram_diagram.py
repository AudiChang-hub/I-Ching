from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QWidget


class HexagramDiagramWidget(QWidget):
    def __init__(self, binary_code: str = "111111", moving_lines: list[int] | None = None, parent=None) -> None:
        super().__init__(parent)
        self._binary_code = binary_code
        self._moving_lines = moving_lines or []
        self.setMinimumHeight(180)
        self.setMinimumWidth(120)

    def set_hexagram(self, binary_code: str, moving_lines: list[int] | None = None) -> None:
        self._binary_code = binary_code
        self._moving_lines = moving_lines or []
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        line_height = 22
        margin_x = 16
        for row, value in enumerate(reversed(self._binary_code)):
            y = 20 + row * line_height
            line_no = 6 - row
            pen = QPen(self.palette().text().color(), 5)
            painter.setPen(pen)
            if value == "1":
                painter.drawLine(margin_x, y, self.width() - margin_x, y)
            else:
                center = self.width() // 2
                painter.drawLine(margin_x, y, center - 14, y)
                painter.drawLine(center + 14, y, self.width() - margin_x, y)
            if line_no in self._moving_lines:
                painter.setPen(QPen(self.palette().highlight().color(), 2))
                painter.drawEllipse(self.width() - 18, y - 5, 8, 8)
        painter.end()
