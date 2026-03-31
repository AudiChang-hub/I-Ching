from __future__ import annotations

from infrastructure.exporters.session_exporter import SessionExporter
from infrastructure.repositories.favorite_repository import FavoriteRepository
from infrastructure.repositories.session_repository import SessionRepository


class SessionUseCase:
    def __init__(
        self,
        session_repository: SessionRepository,
        favorite_repository: FavoriteRepository,
        exporter: SessionExporter,
    ) -> None:
        self._session_repository = session_repository
        self._favorite_repository = favorite_repository
        self._exporter = exporter

    def list_sessions(self, limit: int = 100) -> list[dict]:
        return self._session_repository.list_sessions(limit=limit)

    def get_session(self, session_id: int) -> dict:
        return self._session_repository.get_session_detail(session_id)

    def delete_session(self, session_id: int) -> None:
        self._session_repository.delete_session(session_id)

    def save_note(self, session_id: int, content: str) -> None:
        self._session_repository.save_note(session_id, content)

    def export(self, session_id: int, export_format: str) -> str:
        session = self._session_repository.get_session_detail(session_id)
        return self._exporter.export_session(session, export_format)

    def toggle_favorite_session(self, session_id: int, enabled: bool) -> None:
        self._favorite_repository.set_favorite("session", session_id, enabled)

    def toggle_favorite_hexagram(self, hexagram_id: int, enabled: bool) -> None:
        self._favorite_repository.set_favorite("hexagram", hexagram_id, enabled)

