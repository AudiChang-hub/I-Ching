from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt

from ui.main_window import MainWindow


def test_main_window_can_open_and_complete_one_divination(qtbot, container):
    window = MainWindow(container)
    qtbot.addWidget(window)
    window.show()
    qtbot.wait(200)

    nav = window._nav
    items = [nav.item(index).text() for index in range(nav.count())]
    assert "問卦" in items
    nav.setCurrentRow(items.index("問卦"))

    divination_page = window.pages["問卦"]
    divination_page.question_edit.setPlainText("今天適合談合作嗎")
    qtbot.mouseClick(divination_page.cast_button, Qt.MouseButton.LeftButton)
    qtbot.waitUntil(lambda: "本卦：" in divination_page.preview_label.text(), timeout=3000)

    interpretation_page = window.pages["解卦結果"]
    assert interpretation_page.summary_label.text()

    nav.setCurrentRow(items.index("經典查詢"))
    classics_page = window.pages["經典查詢"]
    classics_page.search_box.setText("乾")
    qtbot.waitUntil(lambda: classics_page.results.count() > 0, timeout=3000)
