from __future__ import annotations

from datetime import datetime

from domain.enums.common import CastingMethod, QuestionType
from domain.models.core import CastingRequest
from domain.services.casting import CastingEngine, CoinCastingService, ManualCastingService, NumberCastingService, TimeCastingService
from domain.services.random_source import FixedRandomSource


def test_coin_casting_can_be_reproduced(container):
    service = CoinCastingService(FixedRandomSource([3]))
    result = service.cast(container.hexagram_repository)
    assert result.primary_hexagram.name_zh == "乾"
    assert result.changed_hexagram.name_zh == "坤"
    assert result.moving_lines == [1, 2, 3, 4, 5, 6]


def test_number_casting_builds_primary_and_changed_hexagram(container):
    service = NumberCastingService()
    result = service.cast("8,5,2", container.hexagram_repository)
    assert result.primary_hexagram.number > 0
    assert result.changed_hexagram.number > 0
    assert result.moving_lines == [2]


def test_time_casting_is_traceable(container):
    service = TimeCastingService()
    result = service.cast(datetime(2026, 3, 31, 15, 0), container.hexagram_repository)
    assert result.casting_detail["timestamp"] == "2026-03-31T15:00"
    assert len(result.moving_lines) == 1


def test_manual_casting_uses_selected_hexagram(container):
    service = ManualCastingService()
    result = service.cast(1, [1], container.hexagram_repository)
    assert result.primary_hexagram.number == 1
    assert result.changed_hexagram.number != 1


def test_casting_engine_dispatches_by_method(container):
    engine = CastingEngine(coin_service=CoinCastingService(FixedRandomSource([2, 2, 2])))
    request = CastingRequest("測試", QuestionType.GENERAL, CastingMethod.COIN)
    result = engine.cast(request, container.hexagram_repository)
    assert result.primary_hexagram.name_zh == "坤"

