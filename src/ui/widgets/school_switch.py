from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QWidget

from domain.enums.common import SchoolMode


class SchoolSwitchWidget(QWidget):
    school_changed = Signal(str)
    mode_changed = Signal(str)

    def __init__(self, schools: list[dict], parent=None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel("流派"))
        self.school_combo = QComboBox()
        for school in schools:
            self.school_combo.addItem(school["name_zh"], school["code"])
        layout.addWidget(self.school_combo)
        layout.addWidget(QLabel("模式"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("單一流派", SchoolMode.SINGLE.value)
        self.mode_combo.addItem("對照模式", SchoolMode.COMPARISON.value)
        self.mode_combo.addItem("綜合整理", SchoolMode.SYNTHESIS.value)
        layout.addWidget(self.mode_combo)
        self.school_combo.currentIndexChanged.connect(lambda: self.school_changed.emit(self.current_school()))
        self.mode_combo.currentIndexChanged.connect(lambda: self.mode_changed.emit(self.current_mode()))

    def current_school(self) -> str:
        return str(self.school_combo.currentData())

    def current_mode(self) -> str:
        return str(self.mode_combo.currentData())

    def set_school(self, school_code: str) -> None:
        index = self.school_combo.findData(school_code)
        if index >= 0:
            self.school_combo.setCurrentIndex(index)

    def set_mode(self, mode_code: str) -> None:
        index = self.mode_combo.findData(mode_code)
        if index >= 0:
            self.mode_combo.setCurrentIndex(index)
