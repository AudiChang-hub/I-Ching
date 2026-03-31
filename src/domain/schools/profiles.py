from __future__ import annotations

from domain.models.core import SchoolProfile


DEFAULT_SCHOOL_PROFILES: list[SchoolProfile] = [
    SchoolProfile(
        code="jingdian",
        name_zh="經典本義",
        description="先依卦辭、爻辭與本卦氣象立意，再引原文說明。",
        tone_style="沉穩、守中、重經文次第",
        reasoning_style="本卦總意優先，次看動爻與變卦",
        guidance_style="先辨局勢，再言進退",
        quote_preference="優先卦辭與動爻",
        emphasis={"本卦": 1.0, "動爻": 0.9, "變卦": 0.7},
    ),
    SchoolProfile(
        code="yili",
        name_zh="義理派",
        description="重視德性修養、關係分寸與處世秩序。",
        tone_style="溫厚、引導、重修為",
        reasoning_style="由象入理，關注內在動機與外在關係",
        guidance_style="重節制與步驟安排",
        quote_preference="優先摘要與白話義理",
        emphasis={"本卦": 0.9, "動爻": 0.7, "變卦": 0.8},
    ),
    SchoolProfile(
        code="guzhan",
        name_zh="古占派",
        description="偏重時位、應期與動爻轉折。",
        tone_style="明白、審勢、重動爻",
        reasoning_style="先看動象，再看變卦所示去向",
        guidance_style="重先後、機會與戒慎",
        quote_preference="優先動爻與吉凶趨勢",
        emphasis={"本卦": 0.7, "動爻": 1.0, "變卦": 0.9},
    ),
]

