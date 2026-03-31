from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime

from PySide6.QtWidgets import QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget

from ui.widgets.card_frame import CardFrame


class AboutPage(QWidget):
    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        self.card = CardFrame("關於 / 診斷")
        self.info = QLabel()
        self.info.setWordWrap(True)
        export_button = QPushButton("匯出診斷資訊")
        export_button.clicked.connect(self._export)
        rebuild_button = QPushButton("重建搜尋索引")
        rebuild_button.clicked.connect(self._rebuild)
        self.card.layout.addWidget(self.info)
        self.card.layout.addWidget(export_button)
        self.card.layout.addWidget(rebuild_button)
        layout.addWidget(self.card)
        self.refresh()

    def refresh(self) -> None:
        model = self._container.diagnostics_use_case.build()
        lines = [
            f"App 版本：{model.app_version}",
            f"Python 版本：{model.python_version}",
            f"SQLite 版本：{model.sqlite_version}",
            f"資料庫路徑：{model.database_path}",
            f"設定檔路徑：{model.settings_path}",
            f"日誌路徑：{model.log_path}",
            f"建置時間：{model.build_time}",
        ] + [f"{key}：{value}" for key, value in model.extra.items()]
        self.info.setText("\n".join(lines))

    def _export(self) -> None:
        target = self._container.paths.export_dir / f"diagnostics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        target.write_text(json.dumps(asdict(self._container.diagnostics_use_case.build()), ensure_ascii=False, indent=2), encoding="utf-8")
        QMessageBox.information(self, "匯出完成", f"診斷資訊已輸出至：\n{target}")

    def _rebuild(self) -> None:
        self._container.hexagram_repository.rebuild_search_index()
        self.refresh()
