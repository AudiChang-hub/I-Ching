from __future__ import annotations

from dataclasses import dataclass, field
from random import SystemRandom
from typing import Protocol


class RandomSource(Protocol):
    def coin(self) -> int:
        raise NotImplementedError


class SecureRandomSource:
    def __init__(self) -> None:
        self._random = SystemRandom()

    def coin(self) -> int:
        return 3 if self._random.randint(0, 1) else 2


@dataclass(slots=True)
class FixedRandomSource:
    values: list[int] = field(default_factory=list)
    _index: int = 0

    def coin(self) -> int:
        value = self.values[self._index % len(self.values)]
        self._index += 1
        return value

