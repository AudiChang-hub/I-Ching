from __future__ import annotations

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class QuoteBlockWidget(QWidget):
    def __init__(self, title: str, content: str, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        heading = QLabel(title)
        heading.setObjectName("quoteTitle")
        body = QLabel(content)
        body.setWordWrap(True)
        body.setObjectName("quoteBody")
        layout.addWidget(heading)
        layout.addWidget(body)
        self.setObjectName("quoteBlock")

