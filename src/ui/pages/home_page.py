from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ui.widgets.card_frame import CardFrame


class HomePage(QWidget):
    navigate_requested = Signal(str)

    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        hero = CardFrame()
        hero_row = QHBoxLayout()
        left = QVBoxLayout()
        title = QLabel("IChing Master Offline")
        title.setStyleSheet("font-size: 28px; font-weight: 700;")
        subtitle = QLabel("像一位沉穩的老師在旁，先聽其事，再帶你觀卦。")
        subtitle.setWordWrap(True)
        self.date_label = QLabel()
        start_button = QPushButton("開始請益")
        start_button.clicked.connect(lambda: self.navigate_requested.emit("問卦"))
        left.addWidget(title)
        left.addWidget(subtitle)
        left.addWidget(self.date_label)
        left.addWidget(start_button, alignment=Qt.AlignmentFlag.AlignLeft)
        hero_row.addLayout(left, 2)
        hero_row.addWidget(QLabel("今日一句：守中有定，乃見其明。"), 1)
        hero.layout.addLayout(hero_row)
        layout.addWidget(hero)

        cards_widget = QWidget()
        self.cards_layout = QGridLayout(cards_widget)
        self.cards_layout.setHorizontalSpacing(16)
        self.cards_layout.setVerticalSpacing(16)
        layout.addWidget(cards_widget)

        bottom_row = QHBoxLayout()
        self.recent_list = QListWidget()
        self.favorite_list = QListWidget()
        recent_card = CardFrame("最近問卦")
        recent_card.layout.addWidget(self.recent_list)
        favorite_card = CardFrame("收藏 / 常看")
        favorite_card.layout.addWidget(self.favorite_list)
        bottom_row.addWidget(recent_card, 2)
        bottom_row.addWidget(favorite_card, 1)
        layout.addLayout(bottom_row, 1)
        self.refresh()

    def refresh(self) -> None:
        self.date_label.setText(datetime.now().strftime("今日日期：%Y-%m-%d"))
        for index in reversed(range(self.cards_layout.count())):
            item = self.cards_layout.itemAt(index)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        for position, card in enumerate(self._container.dashboard_use_case.build_cards()):
            panel = CardFrame(card.title)
            value = QLabel(card.value)
            value.setStyleSheet("font-size: 24px; font-weight: 700;")
            note = QLabel(card.note)
            note.setWordWrap(True)
            panel.layout.addWidget(value)
            panel.layout.addWidget(note)
            self.cards_layout.addWidget(panel, position // 2, position % 2)

        self.recent_list.clear()
        for session in self._container.dashboard_use_case.recent_sessions():
            item = QListWidgetItem(f"{session.question}\n{session.hexagram_label}")
            item.setToolTip(session.summary)
            self.recent_list.addItem(item)

        self.favorite_list.clear()
        favorites = self._container.dashboard_use_case.favorite_hexagrams()
        if not favorites:
            self.favorite_list.addItem("目前尚無收藏，可在解卦或詳情頁加入。")
        else:
            for favorite in favorites:
                self.favorite_list.addItem(f"{favorite['number']}. {favorite['name_zh']}")

