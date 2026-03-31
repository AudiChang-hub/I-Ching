from __future__ import annotations

import json

from domain.models.core import CastingRequest, CastingResult, InterpretationBundle


class SessionRepository:
    def __init__(self, database) -> None:
        self._database = database

    def count_sessions(self) -> int:
        with self._database.connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM divination_sessions").fetchone()[0]

    def save_session(self, request: CastingRequest, casting_result: CastingResult, bundle: InterpretationBundle) -> int:
        sections = bundle.primary_result.sections
        full_text = "\n\n".join(f"{title}\n{content}" for title, content in sections.items())
        with self._database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO divination_sessions (
                    question, question_type, casting_method, school_code,
                    primary_hexagram_id, changed_hexagram_id,
                    moving_lines_json, casting_detail_json,
                    interpretation_summary, interpretation_full
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    request.question,
                    request.question_type.value,
                    request.casting_method.value,
                    bundle.selected_school_code,
                    casting_result.primary_hexagram.id,
                    casting_result.changed_hexagram.id,
                    json.dumps(casting_result.moving_lines, ensure_ascii=False),
                    json.dumps(casting_result.casting_detail, ensure_ascii=False),
                    bundle.primary_result.summary,
                    full_text,
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def list_sessions(self, limit: int = 100) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT s.id, s.question, s.interpretation_summary, s.created_at,
                       sc.name_zh AS school_name,
                       p.number AS primary_number, p.name_zh AS primary_name,
                       c.number AS changed_number, c.name_zh AS changed_name,
                       EXISTS(SELECT 1 FROM favorites f WHERE f.favorite_type = 'session' AND f.target_id = s.id) AS is_favorite
                FROM divination_sessions s
                JOIN schools sc ON sc.code = s.school_code
                JOIN hexagrams p ON p.id = s.primary_hexagram_id
                JOIN hexagrams c ON c.id = s.changed_hexagram_id
                ORDER BY s.created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def get_session_detail(self, session_id: int) -> dict:
        with self._database.connect() as connection:
            row = connection.execute(
                """
                SELECT s.*, sc.name_zh AS school_name,
                       p.number AS primary_number, p.name_zh AS primary_name,
                       c.number AS changed_number, c.name_zh AS changed_name,
                       COALESCE(n.content, '') AS note
                FROM divination_sessions s
                JOIN schools sc ON sc.code = s.school_code
                JOIN hexagrams p ON p.id = s.primary_hexagram_id
                JOIN hexagrams c ON c.id = s.changed_hexagram_id
                LEFT JOIN notes n ON n.session_id = s.id
                WHERE s.id = ?
                """,
                (session_id,),
            ).fetchone()
        if row is None:
            raise LookupError(f"找不到問卦紀錄：{session_id}")
        return dict(row)

    def save_note(self, session_id: int, content: str) -> None:
        with self._database.connect() as connection:
            connection.execute(
                """
                INSERT INTO notes (session_id, content)
                VALUES (?, ?)
                ON CONFLICT(session_id) DO UPDATE SET content = excluded.content, updated_at = CURRENT_TIMESTAMP
                """,
                (session_id, content),
            )
            connection.commit()

    def delete_session(self, session_id: int) -> None:
        with self._database.connect() as connection:
            connection.execute("DELETE FROM divination_sessions WHERE id = ?", (session_id,))
            connection.execute("DELETE FROM favorites WHERE favorite_type = 'session' AND target_id = ?", (session_id,))
            connection.commit()

