from __future__ import annotations

from application.dto.view_models import SearchResultViewModel
from infrastructure.repositories.hexagram_repository import HexagramRepository


class SearchClassicsUseCase:
    def __init__(self, repository: HexagramRepository) -> None:
        self._repository = repository

    def search(self, keyword: str) -> list[SearchResultViewModel]:
        results = []
        for row in self._repository.search(keyword):
            results.append(
                SearchResultViewModel(
                    hexagram_number=row["number"],
                    title=f"{row['number']}. {row['name_zh']}",
                    snippet=row["snippet"],
                )
            )
        return results

