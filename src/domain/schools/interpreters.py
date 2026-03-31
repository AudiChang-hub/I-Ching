from __future__ import annotations

from domain.enums.common import QuestionType, SchoolMode
from domain.models.core import CastingResult, InterpretationResult
from domain.schools.base import SchoolInterpreter

QUESTION_FOCUS = {
    QuestionType.GENERAL: "宜先看整體局勢，不急於取巧。",
    QuestionType.CAREER: "事業之問重在位分、節奏與合作結構。",
    QuestionType.FINANCE: "財務之問重在節制、風險與現金流秩序。",
    QuestionType.RELATIONSHIP: "感情之問重在誠意、回應與界線。",
    QuestionType.SOCIAL: "人際之問重在互信與進退有度。",
    QuestionType.FAMILY: "家庭之問重在角色分工與溝通方式。",
    QuestionType.TIMING: "時機之問重在等待、蓄勢與轉折點。",
    QuestionType.DECISION: "抉擇之問重在主次、得失與承擔。",
    QuestionType.STUDY: "學業之問重在積累、規律與專注。",
    QuestionType.OTHER: "此問宜先釐清邊界，再看可行之路。",
}

SENSITIVE_HINT = "若題目涉及健康、法律或重大投資，請把此卦視為提醒，不取代專業判斷。"


class TemplateInterpreter(SchoolInterpreter):
    def interpret(self, question: str, question_type: QuestionType, casting_result: CastingResult) -> InterpretationResult:
        primary = casting_result.primary_hexagram
        changed = casting_result.changed_hexagram
        moving_lines = casting_result.moving_lines
        guaci = next((text for text in primary.texts if text.text_type == "guaci"), None)
        quote = guaci.content_original if guaci else "【待補原文】"
        plain = guaci.content_plain if guaci else "【待補白話】"

        moving_summary = self._moving_line_summary(casting_result)
        summary = (
            f"{primary.number}. {primary.name_zh} 為主，"
            f"{'以動爻轉機為先' if moving_lines else '以守成觀勢為先'}；"
            f"{QUESTION_FOCUS[question_type]}"
        )
        sections = {
            "問題回應": f"所問之事是「{question or '未明言之事'}」。{QUESTION_FOCUS[question_type]} 此卦顯示先安頓根基，再看是否順勢而行。",
            "本卦總意": f"{primary.number}. {primary.name_zh}：{primary.summary} 依 {self.profile.name_zh} 的看法，{self.profile.reasoning_style}。",
            "動爻重點": moving_summary,
            "變卦提醒": f"變卦為 {changed.number}. {changed.name_zh}。它提示局勢之後續走向：{changed.summary}",
            "行動建議": f"{self.profile.guidance_style}。先做能穩住局面的事，再處理想加速的部分。{SENSITIVE_HINT}",
            "原文引用": quote,
            "白話說明": plain,
            "流派提示": f"{self.profile.description} 語氣取向為：{self.profile.tone_style}。",
        }
        return self._build_result(SchoolMode.SINGLE, summary, sections)

    def _moving_line_summary(self, casting_result: CastingResult) -> str:
        primary = casting_result.primary_hexagram
        moving_lines = casting_result.moving_lines
        if not moving_lines:
            return "本次無動爻，宜以本卦全局為主，不宜過度追逐短期變化。"
        details = []
        for line_no in moving_lines:
            line = next((item for item in primary.lines if item.line_number == line_no), None)
            text = line.text_plain if line and line.text_plain else "【待補爻辭白話】"
            details.append(f"第 {line_no} 爻：{text}")
        prefix = {
            1: "一動爻，宜專看該爻所示。",
            2: "二動爻，主次已有分別，需辨先後。",
            3: "三動爻，轉折已明，宜防搖擺。",
        }.get(len(moving_lines), "多動爻，局勢變化較大，宜守中觀勢。")
        return prefix + " " + " ".join(details)


class JingDianInterpreter(TemplateInterpreter):
    pass


class YiLiInterpreter(TemplateInterpreter):
    pass


class GuZhanInterpreter(TemplateInterpreter):
    pass


class ComparisonInterpreter:
    def build_summary(self, results: list[InterpretationResult]) -> str:
        return "；".join(f"{result.school_name}：{result.summary}" for result in results)


class SynthesisInterpreter:
    def synthesize(self, results: list[InterpretationResult]) -> str:
        common = "三家都認為宜先辨局勢，再定進退。"
        differences = "經典本義重原文次第，義理派重內在修為，古占派重動爻趨勢。"
        return f"{common}{differences}"

