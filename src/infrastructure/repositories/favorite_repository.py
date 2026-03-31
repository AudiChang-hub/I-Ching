from __future__ import annotations


class FavoriteRepository:
    def __init__(self, database) -> None:
        self._database = database

    def count_favorites(self) -> int:
        with self._database.connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM favorites").fetchone()[0]

    def set_favorite(self, favorite_type: str, target_id: int, enabled: bool) -> None:
        with self._database.connect() as connection:
            if enabled:
                connection.execute(
                    "INSERT OR IGNORE INTO favorites (favorite_type, target_id) VALUES (?, ?)",
                    (favorite_type, target_id),
                )
            else:
                connection.execute(
                    "DELETE FROM favorites WHERE favorite_type = ? AND target_id = ?",
                    (favorite_type, target_id),
                )
            connection.commit()

    def list_favorite_hexagrams(self, limit: int = 6) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT h.id, h.number, h.name_zh, h.summary
                FROM favorites f
                JOIN hexagrams h ON h.id = f.target_id
                WHERE f.favorite_type = 'hexagram'
                ORDER BY f.created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def list_favorites(self) -> list[dict]:
        with self._database.connect() as connection:
            hexagram_rows = connection.execute(
                """
                SELECT 'hexagram' AS favorite_type, h.id AS target_id,
                       printf('%d. %s', h.number, h.name_zh) AS title,
                       h.summary AS detail, f.created_at
                FROM favorites f
                JOIN hexagrams h ON h.id = f.target_id
                WHERE f.favorite_type = 'hexagram'
                """
            ).fetchall()
            session_rows = connection.execute(
                """
                SELECT 'session' AS favorite_type, s.id AS target_id,
                       s.question AS title,
                       s.interpretation_summary AS detail, f.created_at
                FROM favorites f
                JOIN divination_sessions s ON s.id = f.target_id
                WHERE f.favorite_type = 'session'
                """
            ).fetchall()
        return [dict(row) for row in list(hexagram_rows) + list(session_rows)]
