from __future__ import annotations

from PySide6.QtWidgets import QPushButton, QTextBrowser, QVBoxLayout, QWidget


class CollapsibleSection(QWidget):
    def __init__(self, title: str, content: str, expanded: bool = True, parent=None) -> None:
        super().__init__(parent)
        self._toggle = QPushButton(title)
        self._toggle.setCheckable(True)
        self._toggle.setChecked(expanded)
        self._toggle.clicked.connect(self._on_toggle)
        self._body = QTextBrowser()
        self._body.setOpenExternalLinks(False)
        self._body.setPlainText(content)
        self._body.setVisible(expanded)
        self._body.setMinimumHeight(90)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._toggle)
        layout.addWidget(self._body)

    def _on_toggle(self) -> None:
        self._body.setVisible(self._toggle.isChecked())

    def set_content(self, content: str) -> None:
        self._body.setPlainText(content)

