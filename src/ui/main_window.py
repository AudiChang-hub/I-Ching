from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QDockWidget,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from ui.dialogs.onboarding_dialog import OnboardingDialog
from ui.pages.about_page import AboutPage
from ui.pages.classics_page import ClassicsPage
from ui.pages.divination_page import DivinationPage
from ui.pages.favorites_page import FavoritesPage
from ui.pages.hexagram_browser_page import HexagramBrowserPage
from ui.pages.home_page import HomePage
from ui.pages.interpretation_page import InterpretationPage
from ui.pages.records_page import RecordsPage
from ui.pages.settings_page import SettingsPage


class MainWindow(QMainWindow):
    def __init__(self, container) -> None:
        super().__init__()
        self._container = container
        self.setWindowTitle("IChing Master Offline")
        self.resize(1500, 960)
        icon_path = Path(__file__).resolve().parent / "resources" / "app_icon.svg"
        self.setWindowIcon(QIcon(str(icon_path)))
        self._apply_theme()

        central = QWidget()
        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(0, 0, 0, 0)
        self.setCentralWidget(central)

        main_row = QWidget()
        row_layout = QVBoxLayout(main_row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        self._nav = QListWidget()
        self._nav.setFixedWidth(210)
        self._stack = QStackedWidget()

        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        split = QWidget()
        split_layout = QVBoxLayout(split)
        split_layout.setContentsMargins(0, 0, 0, 0)
        wrapper = QWidget()
        wrapper_layout = QVBoxLayout(wrapper)
        wrapper_layout.setContentsMargins(0, 0, 0, 0)
        row = QWidget()
        row_h = QVBoxLayout(row)
        row_h.setContentsMargins(0, 0, 0, 0)

        from PySide6.QtWidgets import QHBoxLayout

        content_row = QHBoxLayout()
        content_row.setContentsMargins(0, 0, 0, 0)
        content_row.addWidget(self._nav)
        content_row.addWidget(self._stack, 1)
        row_h.addLayout(content_row)
        wrapper_layout.addWidget(row)
        split_layout.addWidget(wrapper)
        content_layout.addWidget(split)
        body_layout.addWidget(content)
        row_layout.addWidget(body)
        central_layout.addWidget(main_row)

        self._build_toolbar()
        self._build_status_bar()
        self._build_pages()
        self._build_side_panel()
        self._maybe_show_onboarding()

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("主工具列")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        refresh_action = QAction("重新整理", self)
        refresh_action.triggered.connect(self.refresh_all)
        toolbar.addAction(refresh_action)
        seed_action = QAction("資料庫檢查", self)
        seed_action.triggered.connect(lambda: QMessageBox.information(self, "資料庫", "SQLite 與 seed 已在啟動時檢查。"))
        toolbar.addAction(seed_action)

    def _build_status_bar(self) -> None:
        status = QStatusBar()
        self.mode_label = QLabel()
        self.school_label = QLabel()
        status.addPermanentWidget(self.school_label)
        status.addPermanentWidget(self.mode_label)
        self.setStatusBar(status)
        self._refresh_status()

    def _build_pages(self) -> None:
        self.pages = {
            "首頁": HomePage(self._container),
            "問卦": DivinationPage(self._container),
            "解卦結果": InterpretationPage(self._container),
            "經典查詢": ClassicsPage(self._container),
            "卦象總覽": HexagramBrowserPage(self._container),
            "紀錄": RecordsPage(self._container),
            "收藏": FavoritesPage(self._container),
            "設定": SettingsPage(self._container),
            "關於": AboutPage(self._container),
        }
        for name, widget in self.pages.items():
            item = QListWidgetItem(name)
            self._nav.addItem(item)
            self._stack.addWidget(widget)
        self._nav.currentRowChanged.connect(self._stack.setCurrentIndex)
        self._nav.setCurrentRow(0)

        self.pages["首頁"].navigate_requested.connect(self._jump_to_page)
        self.pages["問卦"].result_ready.connect(self._show_result)
        self.pages["紀錄"].open_requested.connect(self._open_session)
        self.pages["設定"].settings_saved.connect(self._on_settings_saved)

    def _build_side_panel(self) -> None:
        dock = QDockWidget("資訊面板", self)
        dock.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        self.info_text = QLabel("資料庫已就緒。\n可由左側導航切換頁面。")
        self.info_text.setWordWrap(True)
        layout.addWidget(self.info_text)
        dock.setWidget(panel)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)

    def _maybe_show_onboarding(self) -> None:
        if not self._container.settings_repository.get_value("show_onboarding", True):
            return
        if self._container.settings_repository.get_value("first_launch_done", False):
            return
        dialog = OnboardingDialog(
            self._container.school_repository.list_enabled(),
            self._container.settings_repository.get_value("default_school", "jingdian"),
            self,
        )
        if dialog.exec():
            self._container.settings_repository.set_value("default_school", dialog.selected_school())
            self._container.settings_repository.set_value("first_launch_done", True)
            self._refresh_status()

    def _show_result(self, result) -> None:
        self.pages["解卦結果"].show_result(result)
        self._jump_to_page("解卦結果")
        self.info_text.setText(
            f"本卦：{result.casting_result.primary_hexagram.name_zh}\n"
            f"動爻：{', '.join(map(str, result.casting_result.moving_lines)) or '無'}\n"
            f"變卦：{result.casting_result.changed_hexagram.name_zh}"
        )

    def _open_session(self, session_id: int) -> None:
        session = self._container.session_use_case.get_session(session_id)
        self.pages["解卦結果"].show_session_detail(session)
        self._jump_to_page("解卦結果")

    def _jump_to_page(self, name: str) -> None:
        names = list(self.pages.keys())
        self._nav.setCurrentRow(names.index(name))

    def _on_settings_saved(self) -> None:
        self._apply_theme()
        self._refresh_status()
        self.refresh_all()

    def refresh_all(self) -> None:
        self.pages["首頁"].refresh()
        self.pages["經典查詢"].refresh()
        self.pages["卦象總覽"].refresh()
        self.pages["紀錄"].refresh()
        self.pages["收藏"].refresh()
        self.pages["設定"].load()
        self.pages["關於"].refresh()

    def _refresh_status(self) -> None:
        school_code = self._container.settings_repository.get_value("default_school", "jingdian")
        mode = self._container.settings_repository.get_value("theme_mode", "light")
        self.school_label.setText(f"預設流派：{school_code}")
        self.mode_label.setText(f"主題：{mode}")

    def _apply_theme(self) -> None:
        theme = self._container.settings_repository.get_value("theme_mode", "light")
        style_path = Path(__file__).resolve().parent / "styles" / ("dark.qss" if theme == "dark" else "light.qss")
        QApplication.instance().setStyleSheet(style_path.read_text(encoding="utf-8") if QApplication.instance() else "")
