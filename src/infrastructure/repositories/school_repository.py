from __future__ import annotations

import json

from domain.models.core import SchoolProfile


class SchoolRepository:
    def __init__(self, database) -> None:
        self._database = database

    def list_enabled(self) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT * FROM schools WHERE enabled = 1 ORDER BY id").fetchall()
        return [dict(row) for row in rows]

    def get_profile(self, code: str) -> SchoolProfile:
        with self._database.connect() as connection:
            school = connection.execute("SELECT * FROM schools WHERE code = ?", (code,)).fetchone()
            if school is None:
                raise LookupError(f"找不到流派：{code}")
            rules = connection.execute(
                "SELECT rule_key, rule_value_json FROM school_rules WHERE school_id = ?",
                (school["id"],),
            ).fetchall()
        emphasis = {}
        for rule in rules:
            if rule["rule_key"] == "emphasis":
                emphasis = json.loads(rule["rule_value_json"])
        return SchoolProfile(
            code=school["code"],
            name_zh=school["name_zh"],
            description=school["description"],
            tone_style=school["tone_style"],
            reasoning_style=school["reasoning_style"],
            guidance_style="先審勢，再定行止",
            quote_preference="卦辭與爻辭",
            emphasis=emphasis,
        )

