from __future__ import annotations

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.card_frame import CardFrame
from ui.widgets.hexagram_diagram import HexagramDiagramWidget


class ClassicsPage(QWidget):
    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)
        left = CardFrame("經典查詢")
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("輸入卦名、關鍵字、原文片段")
        self.search_box.textChanged.connect(self.refresh)
        self.results = QListWidget()
        self.results.currentItemChanged.connect(self._load_detail)
        left.layout.addWidget(self.search_box)
        left.layout.addWidget(self.results)
        layout.addWidget(left, 1)

        right = CardFrame("卦象詳情")
        self.title = QLabel("請先搜尋或選取卦象。")
        self.diagram = HexagramDiagramWidget()
        self.detail = QTextBrowser()
        right.layout.addWidget(self.title)
        right.layout.addWidget(self.diagram)
        right.layout.addWidget(self.detail)
        layout.addWidget(right, 2)
        self.refresh()

    def refresh(self) -> None:
        self.results.clear()
        rows = self._container.search_use_case.search(self.search_box.text())
        for row in rows:
            item = QListWidgetItem(f"{row.title}\n{row.snippet}")
            item.setData(32, row.hexagram_number)
            self.results.addItem(item)
        if self.results.count():
            self.results.setCurrentRow(0)

    def _load_detail(self, current, previous) -> None:
        if current is None:
            return
        number = int(current.data(32))
        detail = self._container.hexagram_repository.get_detail(number)
        hexagram = detail["hexagram"]
        self.title.setText(f"{hexagram.number}. {hexagram.name_zh}｜上卦 {hexagram.upper_trigram}｜下卦 {hexagram.lower_trigram}")
        self.diagram.set_hexagram(hexagram.binary_code)
        texts = [f"{text.text_type}：\n{text.content_original}\n{text.content_plain}" for text in hexagram.texts]
        lines = [f"第 {line.line_number} 爻：{line.text_original}\n{line.text_plain}" for line in hexagram.lines]
        self.detail.setPlainText("\n\n".join(texts + lines))

