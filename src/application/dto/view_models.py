from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class DashboardCard:
    title: str
    value: str
    note: str = ""


@dataclass(slots=True)
class SearchResultViewModel:
    hexagram_number: int
    title: str
    snippet: str


@dataclass(slots=True)
class SessionListItem:
    session_id: int
    created_at: str
    question: str
    school_name: str
    summary: str
    hexagram_label: str
    is_favorite: bool = False


@dataclass(slots=True)
class DiagnosticsViewModel:
    app_version: str
    python_version: str
    sqlite_version: str
    database_path: str
    settings_path: str
    log_path: str
    build_time: str
    extra: dict[str, str] = field(default_factory=dict)

