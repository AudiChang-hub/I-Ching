from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QTextBrowser, QVBoxLayout, QWidget

from ui.widgets.card_frame import CardFrame


class HexagramBrowserPage(QWidget):
    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        left = CardFrame("64 卦總覽")
        self.list_widget = QListWidget()
        self.list_widget.currentItemChanged.connect(self._show_detail)
        left.layout.addWidget(self.list_widget)
        layout.addWidget(left, 1)
        right = CardFrame("卦象摘要")
        self.header = QLabel("請從左側選卦。")
        self.browser = QTextBrowser()
        right.layout.addWidget(self.header)
        right.layout.addWidget(self.browser)
        layout.addWidget(right, 2)
        self.refresh()

    def refresh(self) -> None:
        self.list_widget.clear()
        for row in self._container.hexagram_repository.list_hexagrams():
            item = QListWidgetItem(f"{row['number']}. {row['name_zh']}｜{row['name_alias']}")
            item.setData(32, row["number"])
            self.list_widget.addItem(item)
        if self.list_widget.count():
            self.list_widget.setCurrentRow(0)

    def _show_detail(self, current, previous) -> None:
        if current is None:
            return
        detail = self._container.hexagram_repository.get_detail(int(current.data(32)))
        hexagram = detail["hexagram"]
        self.header.setText(f"{hexagram.number}. {hexagram.name_zh}")
        self.browser.setPlainText(
            f"卦名：{hexagram.name_alias}\n"
            f"上卦：{hexagram.upper_trigram}｜下卦：{hexagram.lower_trigram}\n"
            f"摘要：{hexagram.summary}\n\n"
            + "\n".join(f"第 {line.line_number} 爻：{line.text_plain}" for line in hexagram.lines)
        )

