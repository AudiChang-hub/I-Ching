from __future__ import annotations

from abc import ABC, abstractmethod

from domain.enums.common import QuestionType, SchoolMode
from domain.models.core import CastingResult, InterpretationResult, SchoolProfile


class SchoolInterpreter(ABC):
    def __init__(self, profile: SchoolProfile) -> None:
        self.profile = profile

    @abstractmethod
    def interpret(self, question: str, question_type: QuestionType, casting_result: CastingResult) -> InterpretationResult:
        raise NotImplementedError

    def _build_result(self, mode: SchoolMode, summary: str, sections: dict[str, str]) -> InterpretationResult:
        return InterpretationResult(
            school_code=self.profile.code,
            school_name=self.profile.name_zh,
            mode=mode,
            summary=summary,
            sections=sections,
        )

