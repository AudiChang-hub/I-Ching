from __future__ import annotations

from domain.models.core import Hexagram, HexagramLine, HexagramText


class HexagramRepository:
    def __init__(self, database) -> None:
        self._database = database

    def count_hexagrams(self) -> int:
        with self._database.connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM hexagrams").fetchone()[0]

    def count_search_rows(self) -> int:
        with self._database.connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM hexagram_search").fetchone()[0]

    def list_hexagrams(self) -> list[dict]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT * FROM hexagrams ORDER BY number").fetchall()
        return [dict(row) for row in rows]

    def get_by_number(self, number: int) -> Hexagram:
        return self._map_hexagram("SELECT * FROM hexagrams WHERE number = ?", (number,))

    def get_by_id(self, hexagram_id: int) -> Hexagram:
        return self._map_hexagram("SELECT * FROM hexagrams WHERE id = ?", (hexagram_id,))

    def get_by_binary(self, binary_code: str) -> Hexagram:
        return self._map_hexagram("SELECT * FROM hexagrams WHERE binary_code = ?", (binary_code,))

    def get_detail(self, number: int) -> dict:
        hexagram = self.get_by_number(number)
        return {"hexagram": hexagram, "texts": hexagram.texts, "lines": hexagram.lines}

    def search(self, keyword: str) -> list[dict]:
        if not keyword.strip():
            return [
                {"number": row["number"], "name_zh": row["name_zh"], "snippet": row["summary"]}
                for row in self.list_hexagrams()[:20]
            ]
        with self._database.connect() as connection:
            rows = connection.execute(
                """
                SELECT h.number, h.name_zh,
                       snippet(hexagram_search, 4, '[', ']', '…', 16) AS snippet
                FROM hexagram_search
                JOIN hexagrams h ON h.id = hexagram_search.hexagram_id
                WHERE hexagram_search MATCH ?
                ORDER BY rank
                LIMIT 20
                """,
                (keyword,),
            ).fetchall()
        return [dict(row) for row in rows]

    def rebuild_search_index(self) -> None:
        with self._database.connect() as connection:
            connection.execute("DELETE FROM hexagram_search")
            rows = connection.execute(
                """
                SELECT h.id,
                       h.number,
                       h.name_zh,
                       h.name_alias,
                       h.summary,
                       (
                           SELECT GROUP_CONCAT(payload, ' ')
                           FROM (
                               SELECT ht.content_original || ' ' || ht.content_plain AS payload
                               FROM hexagram_texts ht WHERE ht.hexagram_id = h.id
                               UNION ALL
                               SELECT l.text_original || ' ' || l.text_plain AS payload
                               FROM lines l WHERE l.hexagram_id = h.id
                           )
                       ) AS texts
                FROM hexagrams h
                ORDER BY h.number
                """
            ).fetchall()
            for row in rows:
                connection.execute(
                    """
                    INSERT INTO hexagram_search (hexagram_id, number, name_zh, name_alias, summary, texts)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row["id"],
                        str(row["number"]),
                        row["name_zh"],
                        row["name_alias"],
                        row["summary"],
                        row["texts"] or "",
                    ),
                )
            connection.commit()

    def _map_hexagram(self, sql: str, params: tuple) -> Hexagram:
        with self._database.connect() as connection:
            row = connection.execute(sql, params).fetchone()
            if row is None:
                raise LookupError(f"找不到卦象：{params}")
            text_rows = connection.execute(
                "SELECT * FROM hexagram_texts WHERE hexagram_id = ? ORDER BY text_type",
                (row["id"],),
            ).fetchall()
            line_rows = connection.execute(
                "SELECT * FROM lines WHERE hexagram_id = ? ORDER BY line_number",
                (row["id"],),
            ).fetchall()
        return Hexagram(
            id=row["id"],
            number=row["number"],
            name_zh=row["name_zh"],
            name_alias=row["name_alias"],
            upper_trigram=row["upper_trigram"],
            lower_trigram=row["lower_trigram"],
            binary_code=row["binary_code"],
            summary=row["summary"],
            texts=[
                HexagramText(
                    text_type=text_row["text_type"],
                    content_original=text_row["content_original"],
                    content_plain=text_row["content_plain"],
                    source=text_row["source"],
                )
                for text_row in text_rows
            ],
            lines=[
                HexagramLine(
                    line_number=line_row["line_number"],
                    yin_yang=line_row["yin_yang"],
                    text_original=line_row["text_original"],
                    text_plain=line_row["text_plain"],
                )
                for line_row in line_rows
            ],
        )
