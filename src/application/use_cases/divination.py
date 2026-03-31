from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from domain.enums.common import CastingMethod, QuestionType, SchoolMode
from domain.models.core import CastingRequest, CastingResult, InterpretationBundle
from domain.services.casting import CastingEngine
from domain.services.interpretation import InterpretationEngine
from infrastructure.repositories.hexagram_repository import HexagramRepository
from infrastructure.repositories.school_repository import SchoolRepository
from infrastructure.repositories.session_repository import SessionRepository


@dataclass(slots=True)
class DivinationResult:
    session_id: int
    question: str
    question_type: QuestionType
    casting_result: CastingResult
    bundle: InterpretationBundle


class PerformDivinationUseCase:
    def __init__(
        self,
        casting_engine: CastingEngine,
        interpretation_engine: InterpretationEngine,
        hexagram_repository: HexagramRepository,
        school_repository: SchoolRepository,
        session_repository: SessionRepository,
    ) -> None:
        self._casting_engine = casting_engine
        self._interpretation_engine = interpretation_engine
        self._hexagram_repository = hexagram_repository
        self._school_repository = school_repository
        self._session_repository = session_repository

    def execute(
        self,
        question: str,
        question_type: QuestionType,
        casting_method: CastingMethod,
        school_code: str,
        mode: SchoolMode = SchoolMode.SINGLE,
        number_input: str = "",
        manual_hexagram: int | None = None,
        manual_moving_lines: list[int] | None = None,
        cast_time: datetime | None = None,
    ) -> DivinationResult:
        casting_request = CastingRequest(
            question=question.strip(),
            question_type=question_type,
            casting_method=casting_method,
            number_input=number_input,
            manual_hexagram=manual_hexagram,
            manual_moving_lines=manual_moving_lines or [],
            cast_time=cast_time or datetime.now(),
        )
        casting_result = self._casting_engine.cast(casting_request, self._hexagram_repository)
        bundle = self._interpretation_engine.interpret(
            question=casting_request.question,
            question_type=question_type,
            casting_result=casting_result,
            school_code=school_code,
            mode=mode,
            school_repository=self._school_repository,
        )
        session_id = self._session_repository.save_session(casting_request, casting_result, bundle)
        return DivinationResult(
            session_id=session_id,
            question=casting_request.question,
            question_type=casting_request.question_type,
            casting_result=casting_result,
            bundle=bundle,
        )
