from __future__ import annotations

from PySide6.QtWidgets import QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWidget

from ui.widgets.card_frame import CardFrame


class FavoritesPage(QWidget):
    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        card = CardFrame("收藏")
        self.list_widget = QListWidget()
        card.layout.addWidget(QLabel("可收錄收藏卦象與收藏問卦。"))
        card.layout.addWidget(self.list_widget)
        layout.addWidget(card)
        self.refresh()

    def refresh(self) -> None:
        self.list_widget.clear()
        items = self._container.favorite_repository.list_favorites()
        if not items:
            self.list_widget.addItem("尚無收藏。")
            return
        for item in items:
            self.list_widget.addItem(QListWidgetItem(f"[{item['favorite_type']}] {item['title']}\n{item['detail']}"))

