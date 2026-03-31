from __future__ import annotations

from enum import StrEnum


class CastingMethod(StrEnum):
    COIN = "coin"
    NUMBER = "number"
    TIME = "time"
    MANUAL = "manual"


class QuestionType(StrEnum):
    GENERAL = "綜合"
    CAREER = "事業"
    FINANCE = "財務"
    RELATIONSHIP = "感情"
    SOCIAL = "人際"
    FAMILY = "家庭"
    TIMING = "時機"
    DECISION = "抉擇"
    STUDY = "學業"
    OTHER = "其他"


class SchoolMode(StrEnum):
    SINGLE = "single"
    COMPARISON = "comparison"
    SYNTHESIS = "synthesis"


class ThemeMode(StrEnum):
    LIGHT = "light"
    DARK = "dark"

