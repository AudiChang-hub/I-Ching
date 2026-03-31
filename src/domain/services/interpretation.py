from __future__ import annotations

from domain.enums.common import QuestionType, SchoolMode
from domain.models.core import CastingResult, InterpretationBundle
from domain.schools.interpreters import (
    ComparisonInterpreter,
    GuZhanInterpreter,
    JingDianInterpreter,
    SynthesisInterpreter,
    YiLiInterpreter,
)


class InterpretationEngine:
    def interpret(self, question, question_type: QuestionType, casting_result: CastingResult, school_code: str, mode: SchoolMode, school_repository) -> InterpretationBundle:
        interpreters = {
            "jingdian": JingDianInterpreter(school_repository.get_profile("jingdian")),
            "yili": YiLiInterpreter(school_repository.get_profile("yili")),
            "guzhan": GuZhanInterpreter(school_repository.get_profile("guzhan")),
        }
        selected = interpreters[school_code].interpret(question, question_type, casting_result)
        if mode == SchoolMode.SINGLE:
            return InterpretationBundle(mode=mode, selected_school_code=school_code, primary_result=selected)
        comparison_results = [interpreter.interpret(question, question_type, casting_result) for interpreter in interpreters.values()]
        comparison = ComparisonInterpreter()
        synthesis = SynthesisInterpreter()
        if mode == SchoolMode.COMPARISON:
            primary = selected
            primary.summary = comparison.build_summary(comparison_results)
            return InterpretationBundle(
                mode=mode,
                selected_school_code=school_code,
                primary_result=primary,
                comparison_results=comparison_results,
            )
        primary = selected
        primary.summary = synthesis.synthesize(comparison_results)
        return InterpretationBundle(
            mode=mode,
            selected_school_code=school_code,
            primary_result=primary,
            comparison_results=comparison_results,
            synthesis_text=primary.summary,
        )

