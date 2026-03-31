from __future__ import annotations

from application.dto.view_models import DashboardCard, DiagnosticsViewModel, SessionListItem
from infrastructure.repositories.favorite_repository import FavoriteRepository
from infrastructure.repositories.hexagram_repository import HexagramRepository
from infrastructure.repositories.session_repository import SessionRepository
from infrastructure.repositories.settings_repository import SettingsRepository


class DashboardUseCase:
    def __init__(
        self,
        settings_repository: SettingsRepository,
        session_repository: SessionRepository,
        favorite_repository: FavoriteRepository,
        hexagram_repository: HexagramRepository,
    ) -> None:
        self._settings_repository = settings_repository
        self._session_repository = session_repository
        self._favorite_repository = favorite_repository
        self._hexagram_repository = hexagram_repository

    def build_cards(self) -> list[DashboardCard]:
        default_school = self._settings_repository.get_value("default_school", "jingdian")
        database_status = "已就緒" if self._hexagram_repository.count_hexagrams() else "待匯入"
        favorites_count = self._favorite_repository.count_favorites()
        sessions_count = self._session_repository.count_sessions()
        return [
            DashboardCard("預設流派", str(default_school), "可於設定或解卦頁快速切換"),
            DashboardCard("資料庫狀態", database_status, "SQLite + FTS5 離線索引"),
            DashboardCard("收藏總數", str(favorites_count), "含卦象與問卦紀錄"),
            DashboardCard("問卦紀錄", str(sessions_count), "可重開、重解與匯出"),
        ]

    def recent_sessions(self, limit: int = 5) -> list[SessionListItem]:
        items: list[SessionListItem] = []
        for row in self._session_repository.list_sessions(limit=limit):
            items.append(
                SessionListItem(
                    session_id=row["id"],
                    created_at=row["created_at"],
                    question=row["question"],
                    school_name=row["school_name"],
                    summary=row["interpretation_summary"],
                    hexagram_label=f"{row['primary_number']}. {row['primary_name']} → {row['changed_number']}. {row['changed_name']}",
                    is_favorite=bool(row["is_favorite"]),
                )
            )
        return items

    def favorite_hexagrams(self, limit: int = 6) -> list[dict[str, str]]:
        return self._favorite_repository.list_favorite_hexagrams(limit=limit)


class DiagnosticsUseCase:
    def __init__(self, settings_repository: SettingsRepository, hexagram_repository: HexagramRepository) -> None:
        self._settings_repository = settings_repository
        self._hexagram_repository = hexagram_repository

    def build(self) -> DiagnosticsViewModel:
        runtime = self._settings_repository.runtime_info()
        return DiagnosticsViewModel(
            app_version=runtime["app_version"],
            python_version=runtime["python_version"],
            sqlite_version=runtime["sqlite_version"],
            database_path=runtime["database_path"],
            settings_path=runtime["settings_path"],
            log_path=runtime["log_path"],
            build_time=runtime["build_time"],
            extra={
                "卦象筆數": str(self._hexagram_repository.count_hexagrams()),
                "FTS 筆數": str(self._hexagram_repository.count_search_rows()),
            },
        )

