from __future__ import annotations

from PySide6.QtWidgets import QLabel


class TagLabel(QLabel):
    def __init__(self, text: str, tone: str = "default") -> None:
        super().__init__(text)
        self.setObjectName("tagLabel")
        self.setProperty("tone", tone)

