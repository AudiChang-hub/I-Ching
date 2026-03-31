from __future__ import annotations


def test_database_seed_contains_required_records(container):
    assert container.hexagram_repository.count_hexagrams() == 64
    assert len(container.school_repository.list_enabled()) == 3
    assert container.hexagram_repository.count_search_rows() == 64

