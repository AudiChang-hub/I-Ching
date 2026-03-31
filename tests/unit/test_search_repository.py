from __future__ import annotations


def test_search_can_find_hexagram_name(container):
    rows = container.hexagram_repository.search("乾")
    assert rows
    assert rows[0]["name_zh"] == "乾"

