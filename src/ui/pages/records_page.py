from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.card_frame import CardFrame
from ui.widgets.history_list import HistoryListWidget


class RecordsPage(QWidget):
    open_requested = Signal(int)

    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        self._current_session_id: int | None = None
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)
        list_card = CardFrame("問卦紀錄")
        self.history = HistoryListWidget()
        self.history.session_selected.connect(self._load_session)
        list_card.layout.addWidget(self.history)
        layout.addWidget(list_card, 1)

        detail_card = CardFrame("紀錄詳情")
        self.summary = QLabel("請先選擇左側紀錄。")
        self.summary.setWordWrap(True)
        self.browser = QTextBrowser()
        self.note_edit = QTextEdit()
        action_row = QHBoxLayout()
        self.open_button = QPushButton("開啟結果")
        self.open_button.clicked.connect(self._open_selected)
        self.export_button = QPushButton("匯出 Markdown")
        self.export_button.clicked.connect(self._export_selected)
        self.save_note_button = QPushButton("儲存備註")
        self.save_note_button.clicked.connect(self._save_note)
        self.delete_button = QPushButton("刪除紀錄")
        self.delete_button.clicked.connect(self._delete_selected)
        for button in (self.open_button, self.export_button, self.save_note_button, self.delete_button):
            action_row.addWidget(button)
        detail_card.layout.addWidget(self.summary)
        detail_card.layout.addWidget(self.browser)
        detail_card.layout.addWidget(QLabel("個人備註"))
        detail_card.layout.addWidget(self.note_edit)
        detail_card.layout.addLayout(action_row)
        layout.addWidget(detail_card, 2)
        self.refresh()

    def refresh(self) -> None:
        self.history.set_sessions(self._container.session_use_case.list_sessions())

    def _load_session(self, session_id: int) -> None:
        self._current_session_id = session_id
        session = self._container.session_use_case.get_session(session_id)
        self.summary.setText(session["interpretation_summary"])
        self.browser.setPlainText(session["interpretation_full"])
        self.note_edit.setPlainText(session["note"])

    def _save_note(self) -> None:
        if self._current_session_id is None:
            return
        self._container.session_use_case.save_note(self._current_session_id, self.note_edit.toPlainText())

    def _export_selected(self) -> None:
        if self._current_session_id is None:
            return
        target = self._container.session_use_case.export(self._current_session_id, "md")
        QMessageBox.information(self, "匯出完成", f"已輸出至：\n{target}")

    def _delete_selected(self) -> None:
        if self._current_session_id is None:
            return
        self._container.session_use_case.delete_session(self._current_session_id)
        self._current_session_id = None
        self.refresh()
        self.browser.clear()
        self.note_edit.clear()

    def _open_selected(self) -> None:
        if self._current_session_id is not None:
            self.open_requested.emit(self._current_session_id)

