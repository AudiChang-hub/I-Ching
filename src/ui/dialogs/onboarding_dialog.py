from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QLabel, QVBoxLayout


class OnboardingDialog(QDialog):
    def __init__(self, schools: list[dict], current_school: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("首次導覽")
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        intro = QLabel("這是一套完全離線的 Windows 易經桌面軟體。\n你可以在此先選預設流派，再從問卦、查經、紀錄三條主路徑開始使用。")
        intro.setWordWrap(True)
        self.school_combo = QComboBox()
        for school in schools:
            self.school_combo.addItem(f"{school['name_zh']}：{school['description']}", school["code"])
        index = self.school_combo.findData(current_school)
        if index >= 0:
            self.school_combo.setCurrentIndex(index)
        layout.addWidget(intro)
        layout.addWidget(QLabel("預設流派"))
        layout.addWidget(self.school_combo)
        layout.addWidget(QLabel("主要功能：\n1. 問卦\n2. 查經\n3. 看紀錄"))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)

    def selected_school(self) -> str:
        return str(self.school_combo.currentData())

