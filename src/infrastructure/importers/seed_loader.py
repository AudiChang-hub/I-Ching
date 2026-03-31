from __future__ import annotations

import json
from pathlib import Path


class SeedLoader:
    def __init__(self, seed_dir: Path) -> None:
        self._seed_dir = seed_dir

    def load_json(self, name: str) -> list[dict]:
        target = self._seed_dir / name
        return json.loads(target.read_text(encoding="utf-8"))

