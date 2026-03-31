from __future__ import annotations

TRIGRAM_BINARY: dict[str, str] = {
    "乾": "111",
    "兌": "110",
    "離": "101",
    "震": "100",
    "巽": "011",
    "坎": "010",
    "艮": "001",
    "坤": "000",
}

TRIGRAM_ORDER = ["乾", "兌", "離", "震", "巽", "坎", "艮", "坤"]


def resolve_trigram_by_index(index: int) -> str:
    return TRIGRAM_ORDER[(index - 1) % 8]


def merge_trigrams(lower: str, upper: str) -> str:
    return TRIGRAM_BINARY[lower] + TRIGRAM_BINARY[upper]


def flip_binary(binary_code: str, moving_lines: list[int]) -> str:
    chars = list(binary_code)
    for line in moving_lines:
        index = line - 1
        chars[index] = "0" if chars[index] == "1" else "1"
    return "".join(chars)

