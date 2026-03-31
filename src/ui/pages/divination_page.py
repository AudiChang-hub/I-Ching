from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from domain.enums.common import CastingMethod, QuestionType, SchoolMode
from ui.widgets.card_frame import CardFrame
from ui.widgets.hexagram_diagram import HexagramDiagramWidget
from ui.widgets.step_indicator import StepIndicatorWidget


class DivinationPage(QWidget):
    result_ready = Signal(object)

    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        self.steps = StepIndicatorWidget(["1. 問事", "2. 起卦", "3. 解卦", "4. 留存"])
        self.steps.set_current(1)
        layout.addWidget(self.steps)

        content_row = QHBoxLayout()
        form_card = CardFrame("問卦")
        form = QFormLayout()
        self.question_edit = QTextEdit()
        self.question_edit.setPlaceholderText("請以一句或數句描述所問之事。")
        self.question_type_combo = QComboBox()
        for item in QuestionType:
            self.question_type_combo.addItem(item.value, item)
        self.school_combo = QComboBox()
        for school in self._container.school_repository.list_enabled():
            self.school_combo.addItem(school["name_zh"], school["code"])
        default_school = self._container.settings_repository.get_value("default_school", "jingdian")
        school_index = self.school_combo.findData(default_school)
        if school_index >= 0:
            self.school_combo.setCurrentIndex(school_index)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("單一流派", SchoolMode.SINGLE)
        self.mode_combo.addItem("對照模式", SchoolMode.COMPARISON)
        self.mode_combo.addItem("綜合整理", SchoolMode.SYNTHESIS)
        self.method_combo = QComboBox()
        self.method_combo.addItem("自動銅錢法", CastingMethod.COIN)
        self.method_combo.addItem("數字起卦", CastingMethod.NUMBER)
        self.method_combo.addItem("時間起卦", CastingMethod.TIME)
        self.method_combo.addItem("手動指定", CastingMethod.MANUAL)
        self.method_combo.currentIndexChanged.connect(self._switch_method)
        form.addRow("所問之事", self.question_edit)
        form.addRow("問題類型", self.question_type_combo)
        form.addRow("流派", self.school_combo)
        form.addRow("模式", self.mode_combo)
        form.addRow("起卦方式", self.method_combo)

        self.method_stack = QStackedWidget()
        self.method_stack.addWidget(QLabel("自動銅錢法會記錄六次擲銅錢結果。"))
        number_widget = QWidget()
        number_form = QFormLayout(number_widget)
        self.number_input = QLineEdit()
        self.number_input.setPlaceholderText("例如：314 或 8,5,2")
        number_form.addRow("數字", self.number_input)
        self.method_stack.addWidget(number_widget)
        self.method_stack.addWidget(QLabel("時間起卦採本機時間，規則已寫入文件。"))
        manual_widget = QWidget()
        manual_form = QFormLayout(manual_widget)
        self.manual_hexagram = QSpinBox()
        self.manual_hexagram.setRange(1, 64)
        self.manual_lines = QLineEdit()
        self.manual_lines.setPlaceholderText("例如：2,5")
        manual_form.addRow("本卦卦序", self.manual_hexagram)
        manual_form.addRow("動爻", self.manual_lines)
        self.method_stack.addWidget(manual_widget)
        form.addRow("起卦參數", self.method_stack)
        form_card.layout.addLayout(form)
        self.cast_button = QPushButton("起卦並解讀")
        self.cast_button.clicked.connect(self._cast)
        form_card.layout.addWidget(self.cast_button)
        content_row.addWidget(form_card, 2)

        preview_card = CardFrame("結果預覽")
        self.preview_label = QLabel("起卦後將在此顯示本卦、動爻與變卦。")
        self.preview_label.setWordWrap(True)
        self.preview_diagram = HexagramDiagramWidget()
        self.coin_detail_list = QListWidget()
        preview_card.layout.addWidget(self.preview_label)
        preview_card.layout.addWidget(self.preview_diagram)
        preview_card.layout.addWidget(QLabel("起卦過程"))
        preview_card.layout.addWidget(self.coin_detail_list)
        content_row.addWidget(preview_card, 1)
        layout.addLayout(content_row, 1)

    def _switch_method(self) -> None:
        self.method_stack.setCurrentIndex(self.method_combo.currentIndex())

    def _cast(self) -> None:
        try:
            method_data = self.method_combo.currentData()
            mode_data = self.mode_combo.currentData()
            question_type_data = self.question_type_combo.currentData()
            method = method_data if isinstance(method_data, CastingMethod) else CastingMethod(str(method_data))
            mode = mode_data if isinstance(mode_data, SchoolMode) else SchoolMode(str(mode_data))
            question_type = question_type_data if isinstance(question_type_data, QuestionType) else QuestionType(str(question_type_data))
            result = self._container.divination_use_case.execute(
                question=self.question_edit.toPlainText().strip() or "未命名之問",
                question_type=question_type,
                casting_method=method,
                school_code=str(self.school_combo.currentData()),
                mode=mode,
                number_input=self.number_input.text(),
                manual_hexagram=int(self.manual_hexagram.value()),
                manual_moving_lines=self._parse_manual_lines(),
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.warning(self, "起卦失敗", str(exc))
            return
        casting = result.casting_result
        self.preview_label.setText(
            f"本卦：{casting.primary_hexagram.number}. {casting.primary_hexagram.name_zh}\n"
            f"動爻：{', '.join(map(str, casting.moving_lines)) or '無'}\n"
            f"變卦：{casting.changed_hexagram.number}. {casting.changed_hexagram.name_zh}"
        )
        self.preview_diagram.set_hexagram(casting.primary_hexagram.binary_code, casting.moving_lines)
        self.coin_detail_list.clear()
        for line in casting.lines:
            coins = " / ".join(map(str, line.coins)) if line.coins else "規則推導"
            self.coin_detail_list.addItem(QListWidgetItem(f"第 {line.line_number} 爻：{line.display}（{coins}）"))
        self.steps.set_current(2)
        self.result_ready.emit(result)

    def _parse_manual_lines(self) -> list[int]:
        text = self.manual_lines.text().strip()
        if not text:
            return []
        return [int(chunk.strip()) for chunk in text.replace("，", ",").split(",") if chunk.strip()]
