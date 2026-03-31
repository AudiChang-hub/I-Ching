from __future__ import annotations

from domain.enums.common import CastingMethod, QuestionType, SchoolMode
from domain.models.core import CastingRequest
from domain.services.casting import CastingEngine, CoinCastingService
from domain.services.interpretation import InterpretationEngine
from domain.services.random_source import FixedRandomSource


def test_interpretation_output_contains_required_sections(container):
    casting = CastingEngine(coin_service=CoinCastingService(FixedRandomSource([3]))).cast(
        CastingRequest("事業如何", QuestionType.CAREER, CastingMethod.COIN),
        container.hexagram_repository,
    )
    bundle = InterpretationEngine().interpret(
        question="事業如何",
        question_type=QuestionType.CAREER,
        casting_result=casting,
        school_code="jingdian",
        mode=SchoolMode.SINGLE,
        school_repository=container.school_repository,
    )
    assert "問題回應" in bundle.primary_result.sections
    assert "本卦總意" in bundle.primary_result.sections
    assert "行動建議" in bundle.primary_result.sections


def test_interpretation_supports_comparison_mode(container):
    casting = CastingEngine(coin_service=CoinCastingService(FixedRandomSource([3]))).cast(
        CastingRequest("感情如何", QuestionType.RELATIONSHIP, CastingMethod.COIN),
        container.hexagram_repository,
    )
    bundle = InterpretationEngine().interpret(
        question="感情如何",
        question_type=QuestionType.RELATIONSHIP,
        casting_result=casting,
        school_code="yili",
        mode=SchoolMode.COMPARISON,
        school_repository=container.school_repository,
    )
    assert bundle.mode == SchoolMode.COMPARISON
    assert len(bundle.comparison_results) == 3
    assert "經典本義" in bundle.primary_result.summary

