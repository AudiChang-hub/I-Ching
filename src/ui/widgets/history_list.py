from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QListWidget, QListWidgetItem


class HistoryListWidget(QListWidget):
    session_selected = Signal(int)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.currentItemChanged.connect(self._emit_session)

    def set_sessions(self, sessions: list[dict]) -> None:
        self.clear()
        for session in sessions:
            item = QListWidgetItem(f"{session['created_at']}  {session['question']}")
            item.setData(32, session["id"])
            self.addItem(item)

    def _emit_session(self, current, previous) -> None:
        if current is not None:
            self.session_selected.emit(int(current.data(32)))

