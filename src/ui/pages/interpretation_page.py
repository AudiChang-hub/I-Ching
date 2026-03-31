from __future__ import annotations

import json

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from domain.enums.common import QuestionType, SchoolMode
from domain.models.core import CastingResult
from domain.services.interpretation import InterpretationEngine
from ui.widgets.card_frame import CardFrame
from ui.widgets.collapsible_section import CollapsibleSection
from ui.widgets.hexagram_diagram import HexagramDiagramWidget
from ui.widgets.school_switch import SchoolSwitchWidget


class InterpretationPage(QWidget):
    def __init__(self, container, parent=None) -> None:
        super().__init__(parent)
        self._container = container
        self._current_result = None
        self._current_bundle = None
        self._current_session_id = None
        self._current_hexagram_id = None
        self._current_question = ""
        self._current_question_type = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)
        self.switch_widget = SchoolSwitchWidget(self._container.school_repository.list_enabled())
        self.switch_widget.school_changed.connect(self._reinterpret)
        self.switch_widget.mode_changed.connect(self._reinterpret)
        layout.addWidget(self.switch_widget)

        summary_card = CardFrame("結論摘要")
        self.summary_label = QLabel("尚未起卦。")
        self.summary_label.setWordWrap(True)
        summary_card.layout.addWidget(self.summary_label)
        action_row = QHBoxLayout()
        self.favorite_session_button = QPushButton("收藏本次問卦")
        self.favorite_session_button.clicked.connect(self._favorite_session)
        self.favorite_hexagram_button = QPushButton("收藏本卦")
        self.favorite_hexagram_button.clicked.connect(self._favorite_hexagram)
        self.export_txt_button = QPushButton("匯出文字")
        self.export_txt_button.clicked.connect(lambda: self._export("txt"))
        self.export_md_button = QPushButton("匯出 Markdown")
        self.export_md_button.clicked.connect(lambda: self._export("md"))
        self.export_html_button = QPushButton("列印友善版")
        self.export_html_button.clicked.connect(lambda: self._export("html"))
        for button in (
            self.favorite_session_button,
            self.favorite_hexagram_button,
            self.export_txt_button,
            self.export_md_button,
            self.export_html_button,
        ):
            action_row.addWidget(button)
        summary_card.layout.addLayout(action_row)
        layout.addWidget(summary_card)

        diagram_row = QHBoxLayout()
        primary_card = CardFrame("本卦")
        self.primary_title = QLabel("未定")
        self.primary_diagram = HexagramDiagramWidget()
        primary_card.layout.addWidget(self.primary_title)
        primary_card.layout.addWidget(self.primary_diagram)
        changed_card = CardFrame("變卦")
        self.changed_title = QLabel("未定")
        self.changed_diagram = HexagramDiagramWidget()
        changed_card.layout.addWidget(self.changed_title)
        changed_card.layout.addWidget(self.changed_diagram)
        diagram_row.addWidget(primary_card)
        diagram_row.addWidget(changed_card)
        layout.addLayout(diagram_row)

        self.sections_card = CardFrame("老師解卦")
        self.sections_layout = QVBoxLayout()
        self.sections_card.layout.addLayout(self.sections_layout)
        layout.addWidget(self.sections_card, 1)

        self.comparison_tabs = QTabWidget()
        self.comparison_tabs.hide()
        layout.addWidget(self.comparison_tabs, 1)

    def show_result(self, result) -> None:
        self._current_result = result.casting_result
        self._current_bundle = result.bundle
        self._current_session_id = result.session_id
        self._current_hexagram_id = result.casting_result.primary_hexagram.id
        self._current_question = result.question
        self._current_question_type = result.question_type
        self.switch_widget.set_school(result.bundle.selected_school_code)
        self.switch_widget.set_mode(result.bundle.mode.value)
        self._render_bundle(result.bundle)
        self.primary_title.setText(f"{self._current_result.primary_hexagram.number}. {self._current_result.primary_hexagram.name_zh}")
        self.changed_title.setText(f"{self._current_result.changed_hexagram.number}. {self._current_result.changed_hexagram.name_zh}")
        self.primary_diagram.set_hexagram(self._current_result.primary_hexagram.binary_code, self._current_result.moving_lines)
        self.changed_diagram.set_hexagram(self._current_result.changed_hexagram.binary_code)

    def show_session_detail(self, session: dict) -> None:
        self._current_session_id = int(session["id"])
        self._current_hexagram_id = int(session["primary_hexagram_id"])
        self._current_question = session["question"]
        self._current_question_type = QuestionType(session["question_type"])
        moving_lines = json.loads(session["moving_lines_json"])
        self._current_result = CastingResult(
            primary_hexagram=self._container.hexagram_repository.get_by_id(int(session["primary_hexagram_id"])),
            changed_hexagram=self._container.hexagram_repository.get_by_id(int(session["changed_hexagram_id"])),
            moving_lines=moving_lines,
            lines=[],
            casting_detail=json.loads(session["casting_detail_json"]),
        )
        self.switch_widget.set_school(session["school_code"])
        self.summary_label.setText(session["interpretation_summary"])
        self.primary_title.setText(f"{session['primary_number']}. {session['primary_name']}")
        self.changed_title.setText(f"{session['changed_number']}. {session['changed_name']}")
        self.primary_diagram.set_hexagram(self._current_result.primary_hexagram.binary_code, moving_lines)
        self.changed_diagram.set_hexagram(self._current_result.changed_hexagram.binary_code)
        for index in reversed(range(self.sections_layout.count())):
            widget = self.sections_layout.itemAt(index).widget()
            if widget:
                widget.deleteLater()
        self.sections_layout.addWidget(CollapsibleSection("歷史解卦全文", session["interpretation_full"], True))

    def _render_bundle(self, bundle) -> None:
        self.summary_label.setText(bundle.primary_result.summary)
        for index in reversed(range(self.sections_layout.count())):
            widget = self.sections_layout.itemAt(index).widget()
            if widget:
                widget.deleteLater()
        for title, content in bundle.primary_result.sections.items():
            self.sections_layout.addWidget(CollapsibleSection(title, content, title in ("問題回應", "本卦總意")))
        self.comparison_tabs.clear()
        if bundle.mode == SchoolMode.COMPARISON:
            self.comparison_tabs.show()
            for result in bundle.comparison_results:
                browser = QTextBrowser()
                browser.setPlainText("\n\n".join(f"{key}\n{value}" for key, value in result.sections.items()))
                self.comparison_tabs.addTab(browser, result.school_name)
        else:
            self.comparison_tabs.hide()

    def _favorite_session(self) -> None:
        if self._current_session_id is None:
            return
        self._container.session_use_case.toggle_favorite_session(self._current_session_id, True)
        QMessageBox.information(self, "已收藏", "本次問卦已加入收藏。")

    def _favorite_hexagram(self) -> None:
        if self._current_hexagram_id is None:
            return
        self._container.session_use_case.toggle_favorite_hexagram(self._current_hexagram_id, True)
        QMessageBox.information(self, "已收藏", "本卦已加入收藏。")

    def _export(self, export_format: str) -> None:
        if self._current_session_id is None:
            return
        target = self._container.session_use_case.export(self._current_session_id, export_format)
        QMessageBox.information(self, "匯出完成", f"已輸出至：\n{target}")

    def _reinterpret(self, _value: str) -> None:
        if self._current_result is None or self._current_question_type is None:
            return
        mode = SchoolMode(self.switch_widget.current_mode())
        bundle = InterpretationEngine().interpret(
            question=self._current_question,
            question_type=self._current_question_type,
            casting_result=self._current_result,
            school_code=self.switch_widget.current_school(),
            mode=mode,
            school_repository=self._container.school_repository,
        )
        self._current_bundle = bundle
        self._render_bundle(bundle)
