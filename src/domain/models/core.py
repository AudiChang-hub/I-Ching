from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from domain.enums.common import CastingMethod, QuestionType, SchoolMode


@dataclass(slots=True)
class HexagramLine:
    line_number: int
    yin_yang: str
    text_original: str
    text_plain: str


@dataclass(slots=True)
class HexagramText:
    text_type: str
    content_original: str
    content_plain: str
    source: str


@dataclass(slots=True)
class Hexagram:
    id: int
    number: int
    name_zh: str
    name_alias: str
    upper_trigram: str
    lower_trigram: str
    binary_code: str
    summary: str
    texts: list[HexagramText] = field(default_factory=list)
    lines: list[HexagramLine] = field(default_factory=list)


@dataclass(slots=True)
class CastingLine:
    line_number: int
    total: int
    display: str
    is_yang: bool
    is_moving: bool
    coins: list[int]


@dataclass(slots=True)
class CastingResult:
    primary_hexagram: Hexagram
    changed_hexagram: Hexagram
    moving_lines: list[int]
    lines: list[CastingLine]
    casting_detail: dict[str, object]


@dataclass(slots=True)
class SchoolProfile:
    code: str
    name_zh: str
    description: str
    tone_style: str
    reasoning_style: str
    guidance_style: str
    quote_preference: str
    emphasis: dict[str, float]


@dataclass(slots=True)
class InterpretationResult:
    school_code: str
    school_name: str
    mode: SchoolMode
    summary: str
    sections: dict[str, str]


@dataclass(slots=True)
class InterpretationBundle:
    mode: SchoolMode
    selected_school_code: str
    primary_result: InterpretationResult
    comparison_results: list[InterpretationResult] = field(default_factory=list)
    synthesis_text: str = ""


@dataclass(slots=True)
class CastingRequest:
    question: str
    question_type: QuestionType
    casting_method: CastingMethod
    number_input: str = ""
    manual_hexagram: int | None = None
    manual_moving_lines: list[int] = field(default_factory=list)
    cast_time: datetime = field(default_factory=datetime.now)

