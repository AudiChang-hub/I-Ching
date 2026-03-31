from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QLabel,
    QSpinBox,
    QVBoxLayout,
    QWidget,
    QPushButton,
)

from ui.widgets.card_frame import CardFrame


class SettingsPage(QWidget):
    settings_saved = Signal()

    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        card = CardFrame("設定")
        form = QFormLayout()
        self.default_school = QComboBox()
        for school in self._container.school_repository.list_enabled():
            self.default_school.addItem(school["name_zh"], school["code"])
        self.default_casting = QComboBox()
        self.default_casting.addItem("自動銅錢法", "coin")
        self.default_casting.addItem("數字起卦", "number")
        self.default_casting.addItem("時間起卦", "time")
        self.theme_mode = QComboBox()
        self.theme_mode.addItem("亮色", "light")
        self.theme_mode.addItem("暗色", "dark")
        self.font_scale = QSpinBox()
        self.font_scale.setRange(90, 140)
        self.show_original = QCheckBox("顯示原文")
        self.show_plain = QCheckBox("顯示白話")
        self.show_steps = QCheckBox("顯示詳細解卦步驟")
        self.show_onboarding = QCheckBox("啟用新手導覽")
        self.show_advanced = QCheckBox("顯示進階功能")
        form.addRow("預設流派", self.default_school)
        form.addRow("預設起卦方式", self.default_casting)
        form.addRow("主題", self.theme_mode)
        form.addRow("字體大小", self.font_scale)
        form.addRow("資料檔路徑", QLabel(str(self._container.paths.database_path)))
        form.addRow("匯出資料夾", QLabel(str(self._container.paths.export_dir)))
        form.addRow("", self.show_original)
        form.addRow("", self.show_plain)
        form.addRow("", self.show_steps)
        form.addRow("", self.show_onboarding)
        form.addRow("", self.show_advanced)
        card.layout.addLayout(form)
        save_button = QPushButton("儲存設定")
        save_button.clicked.connect(self._save)
        card.layout.addWidget(save_button)
        layout.addWidget(card)
        self.load()

    def load(self) -> None:
        settings = self._container.settings_repository.list_all()
        self.default_school.setCurrentIndex(self.default_school.findData(settings["default_school"]))
        self.default_casting.setCurrentIndex(self.default_casting.findData(settings["default_casting_method"]))
        self.theme_mode.setCurrentIndex(self.theme_mode.findData(settings["theme_mode"]))
        self.font_scale.setValue(int(settings["font_scale"]))
        self.show_original.setChecked(bool(settings["show_original"]))
        self.show_plain.setChecked(bool(settings["show_plain"]))
        self.show_steps.setChecked(bool(settings["show_steps"]))
        self.show_onboarding.setChecked(bool(settings["show_onboarding"]))
        self.show_advanced.setChecked(bool(settings["show_advanced"]))

    def _save(self) -> None:
        pairs = {
            "default_school": self.default_school.currentData(),
            "default_casting_method": self.default_casting.currentData(),
            "theme_mode": self.theme_mode.currentData(),
            "font_scale": self.font_scale.value(),
            "show_original": self.show_original.isChecked(),
            "show_plain": self.show_plain.isChecked(),
            "show_steps": self.show_steps.isChecked(),
            "show_onboarding": self.show_onboarding.isChecked(),
            "show_advanced": self.show_advanced.isChecked(),
        }
        for key, value in pairs.items():
            self._container.settings_repository.set_value(key, value)
        self.settings_saved.emit()
