from __future__ import annotations

from application.use_cases.divination import PerformDivinationUseCase
from domain.enums.common import CastingMethod, QuestionType, SchoolMode
from domain.services.casting import CastingEngine, CoinCastingService
from domain.services.interpretation import InterpretationEngine
from domain.services.random_source import FixedRandomSource


def test_divination_flow_can_save_reload_and_export(container):
    use_case = PerformDivinationUseCase(
        casting_engine=CastingEngine(coin_service=CoinCastingService(FixedRandomSource([3]))),
        interpretation_engine=InterpretationEngine(),
        hexagram_repository=container.hexagram_repository,
        school_repository=container.school_repository,
        session_repository=container.session_repository,
    )
    result = use_case.execute(
        question="今年是否適合轉職",
        question_type=QuestionType.CAREER,
        casting_method=CastingMethod.COIN,
        school_code="guzhan",
        mode=SchoolMode.SINGLE,
    )
    saved = container.session_use_case.get_session(result.session_id)
    assert saved["question"] == "今年是否適合轉職"
    container.session_use_case.save_note(result.session_id, "測試備註")
    saved = container.session_use_case.get_session(result.session_id)
    assert saved["note"] == "測試備註"
    export_target = container.session_use_case.export(result.session_id, "txt")
    assert export_target.endswith(".txt")

