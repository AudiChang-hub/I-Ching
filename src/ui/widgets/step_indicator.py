from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget


class StepIndicatorWidget(QWidget):
    def __init__(self, steps: list[str], parent=None) -> None:
        super().__init__(parent)
        self._labels: list[QLabel] = []
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        for text in steps:
            label = QLabel(text)
            label.setObjectName("stepLabel")
            self._labels.append(label)
            layout.addWidget(label)
        layout.addStretch(1)

    def set_current(self, index: int) -> None:
        for idx, label in enumerate(self._labels):
            label.setProperty("active", idx <= index)
            label.style().unpolish(label)
            label.style().polish(label)

