from __future__ import annotations

from datetime import datetime

from domain.enums.common import CastingMethod
from domain.models.core import CastingLine, CastingRequest, CastingResult
from domain.rules.trigrams import flip_binary, merge_trigrams, resolve_trigram_by_index
from domain.services.random_source import RandomSource, SecureRandomSource


class CoinCastingService:
    def __init__(self, random_source: RandomSource | None = None) -> None:
        self._random_source = random_source or SecureRandomSource()

    def cast(self, repository) -> CastingResult:
        lines: list[CastingLine] = []
        binary_parts: list[str] = []
        moving_lines: list[int] = []
        for line_number in range(1, 7):
            coins = [self._random_source.coin() for _ in range(3)]
            total = sum(coins)
            is_yang = total in (7, 9)
            is_moving = total in (6, 9)
            binary_parts.append("1" if is_yang else "0")
            if is_moving:
                moving_lines.append(line_number)
            lines.append(
                CastingLine(
                    line_number=line_number,
                    total=total,
                    display={6: "老陰", 7: "少陽", 8: "少陰", 9: "老陽"}[total],
                    is_yang=is_yang,
                    is_moving=is_moving,
                    coins=coins,
                )
            )
        primary_binary = "".join(binary_parts)
        changed_binary = flip_binary(primary_binary, moving_lines)
        primary = repository.get_by_binary(primary_binary)
        changed = repository.get_by_binary(changed_binary)
        return CastingResult(
            primary_hexagram=primary,
            changed_hexagram=changed,
            moving_lines=moving_lines,
            lines=lines,
            casting_detail={"method": CastingMethod.COIN.value, "coin_lines": [line.coins for line in lines]},
        )


class NumberCastingService:
    def cast(self, number_input: str, repository) -> CastingResult:
        values = [int(chunk.strip()) for chunk in number_input.replace("，", ",").split(",") if chunk.strip()]
        if not values:
            raise ValueError("數字起卦需要輸入 1 組或 3 組數字。")
        if len(values) == 1:
            full_value = values[0]
            digits_sum = sum(int(char) for char in str(abs(full_value)))
            upper_index = digits_sum % 8 or 8
            lower_index = full_value % 8 or 8
            moving_line = (digits_sum + full_value) % 6 or 6
        elif len(values) == 3:
            upper_index = values[0] % 8 or 8
            lower_index = values[1] % 8 or 8
            moving_line = values[2] % 6 or 6
        else:
            raise ValueError("數字起卦只支援 1 組或 3 組數字。")
        return self._build_result(upper_index, lower_index, [moving_line], repository, {"numbers": values})

    def _build_result(self, upper_index: int, lower_index: int, moving_lines: list[int], repository, detail: dict) -> CastingResult:
        upper = resolve_trigram_by_index(upper_index)
        lower = resolve_trigram_by_index(lower_index)
        primary_binary = merge_trigrams(lower, upper)
        changed_binary = flip_binary(primary_binary, moving_lines)
        primary = repository.get_by_binary(primary_binary)
        changed = repository.get_by_binary(changed_binary)
        lines = self._build_virtual_lines(primary_binary, moving_lines)
        return CastingResult(
            primary_hexagram=primary,
            changed_hexagram=changed,
            moving_lines=moving_lines,
            lines=lines,
            casting_detail={"method": CastingMethod.NUMBER.value, **detail, "upper_trigram": upper, "lower_trigram": lower},
        )

    def _build_virtual_lines(self, binary_code: str, moving_lines: list[int]) -> list[CastingLine]:
        lines: list[CastingLine] = []
        for index, value in enumerate(binary_code, start=1):
            is_yang = value == "1"
            is_moving = index in moving_lines
            display = "老陽" if is_yang and is_moving else "老陰" if (not is_yang and is_moving) else "少陽" if is_yang else "少陰"
            lines.append(CastingLine(index, 9 if is_yang else 8, display, is_yang, is_moving, []))
        return lines


class TimeCastingService(NumberCastingService):
    def cast(self, cast_time: datetime, repository) -> CastingResult:
        upper_index = (cast_time.year + cast_time.month + cast_time.day) % 8 or 8
        lower_index = (cast_time.year + cast_time.month + cast_time.day + cast_time.hour) % 8 or 8
        moving_line = (cast_time.year + cast_time.month + cast_time.day + cast_time.hour) % 6 or 6
        return self._build_result(
            upper_index,
            lower_index,
            [moving_line],
            repository,
            {
                "timestamp": cast_time.isoformat(timespec="minutes"),
                "rule": "年+月+日取上卦，年+月+日+時取下卦與動爻",
            },
        )


class ManualCastingService(NumberCastingService):
    def cast(self, hexagram_number: int, moving_lines: list[int], repository) -> CastingResult:
        primary = repository.get_by_number(hexagram_number)
        changed_binary = flip_binary(primary.binary_code, moving_lines)
        changed = repository.get_by_binary(changed_binary)
        lines = self._build_virtual_lines(primary.binary_code, moving_lines)
        return CastingResult(
            primary_hexagram=primary,
            changed_hexagram=changed,
            moving_lines=moving_lines,
            lines=lines,
            casting_detail={"method": CastingMethod.MANUAL.value, "hexagram_number": hexagram_number, "moving_lines": moving_lines},
        )


class CastingEngine:
    def __init__(
        self,
        coin_service: CoinCastingService | None = None,
        number_service: NumberCastingService | None = None,
        time_service: TimeCastingService | None = None,
        manual_service: ManualCastingService | None = None,
    ) -> None:
        self._coin_service = coin_service or CoinCastingService()
        self._number_service = number_service or NumberCastingService()
        self._time_service = time_service or TimeCastingService()
        self._manual_service = manual_service or ManualCastingService()

    def cast(self, request: CastingRequest, repository) -> CastingResult:
        if request.casting_method == CastingMethod.COIN:
            return self._coin_service.cast(repository)
        if request.casting_method == CastingMethod.NUMBER:
            return self._number_service.cast(request.number_input, repository)
        if request.casting_method == CastingMethod.TIME:
            return self._time_service.cast(request.cast_time, repository)
        if request.casting_method == CastingMethod.MANUAL:
            if not request.manual_hexagram:
                raise ValueError("手動模式需要指定本卦。")
            return self._manual_service.cast(request.manual_hexagram, request.manual_moving_lines, repository)
        raise ValueError(f"不支援的起卦方式：{request.casting_method}")

