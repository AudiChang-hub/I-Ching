from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from application.use_cases.dashboard import DashboardUseCase, DiagnosticsUseCase
from application.use_cases.divination import PerformDivinationUseCase
from application.use_cases.search import SearchClassicsUseCase
from application.use_cases.sessions import SessionUseCase
from domain.services.casting import CastingEngine
from domain.services.interpretation import InterpretationEngine
from infrastructure.db.database import Database
from infrastructure.exporters.session_exporter import SessionExporter
from infrastructure.importers.seed_loader import SeedLoader
from infrastructure.logging.config import configure_logging
from infrastructure.repositories.favorite_repository import FavoriteRepository
from infrastructure.repositories.hexagram_repository import HexagramRepository
from infrastructure.repositories.school_repository import SchoolRepository
from infrastructure.repositories.session_repository import SessionRepository
from infrastructure.repositories.settings_repository import SettingsRepository
from infrastructure.settings.app_paths import AppPaths


@dataclass(slots=True)
class AppContainer:
    paths: AppPaths
    database: Database
    settings_repository: SettingsRepository
    hexagram_repository: HexagramRepository
    school_repository: SchoolRepository
    session_repository: SessionRepository
    favorite_repository: FavoriteRepository
    dashboard_use_case: DashboardUseCase
    diagnostics_use_case: DiagnosticsUseCase
    divination_use_case: PerformDivinationUseCase
    search_use_case: SearchClassicsUseCase
    session_use_case: SessionUseCase


def seed_database(database: Database, paths: AppPaths) -> None:
    loader = SeedLoader(paths.seed_dir)
    hexagrams = loader.load_json("hexagrams.json")
    schools = loader.load_json("schools.json")
    with database.connect() as connection:
        for item in hexagrams:
            connection.execute(
                """
                INSERT OR REPLACE INTO hexagrams (
                    id, number, name_zh, name_alias, upper_trigram, lower_trigram, binary_code, summary
                )
                VALUES (
                    COALESCE((SELECT id FROM hexagrams WHERE number = ?), NULL),
                    ?, ?, ?, ?, ?, ?, ?
                )
                """,
                (
                    item["number"],
                    item["number"],
                    item["name_zh"],
                    item.get("name_alias", ""),
                    item["upper_trigram"],
                    item["lower_trigram"],
                    item["binary_code"],
                    item["summary"],
                ),
            )
            hexagram_id = connection.execute("SELECT id FROM hexagrams WHERE number = ?", (item["number"],)).fetchone()[0]
            texts = item.get("texts", [])
            if not texts:
                texts = [
                    {
                        "text_type": "guaci",
                        "content_original": item.get("guaci_original", "【待補卦辭原文】"),
                        "content_plain": item.get("guaci_plain", item["summary"]),
                        "source": item.get("source", "本專案整理"),
                    },
                    {
                        "text_type": "summary",
                        "content_original": item["summary"],
                        "content_plain": item["summary"],
                        "source": "本專案整理",
                    },
                ]
            for text in texts:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO hexagram_texts (
                        id, hexagram_id, text_type, content_original, content_plain, source
                    )
                    VALUES (
                        COALESCE((SELECT id FROM hexagram_texts WHERE hexagram_id = ? AND text_type = ?), NULL),
                        ?, ?, ?, ?, ?
                    )
                    """,
                    (
                        hexagram_id,
                        text["text_type"],
                        hexagram_id,
                        text["text_type"],
                        text["content_original"],
                        text["content_plain"],
                        text["source"],
                    ),
                )
            lines = item.get("lines", [])
            if not lines:
                lines = [
                    {
                        "line_number": line_number,
                        "yin_yang": "陽" if item["binary_code"][line_number - 1] == "1" else "陰",
                        "text_original": f"【待補 {item['name_zh']} 第 {line_number} 爻原文】",
                        "text_plain": f"{item['name_zh']} 第 {line_number} 爻：宜審勢守中，待資料補完。",
                    }
                    for line_number in range(1, 7)
                ]
            for line in lines:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO lines (
                        id, hexagram_id, line_number, yin_yang, text_original, text_plain
                    )
                    VALUES (
                        COALESCE((SELECT id FROM lines WHERE hexagram_id = ? AND line_number = ?), NULL),
                        ?, ?, ?, ?, ?
                    )
                    """,
                    (
                        hexagram_id,
                        line["line_number"],
                        hexagram_id,
                        line["line_number"],
                        line["yin_yang"],
                        line["text_original"],
                        line["text_plain"],
                    ),
                )
        for school in schools:
            connection.execute(
                """
                INSERT OR REPLACE INTO schools (
                    id, code, name_zh, description, tone_style, reasoning_style, enabled
                )
                VALUES (
                    COALESCE((SELECT id FROM schools WHERE code = ?), NULL),
                    ?, ?, ?, ?, ?, ?
                )
                """,
                (
                    school["code"],
                    school["code"],
                    school["name_zh"],
                    school["description"],
                    school["tone_style"],
                    school["reasoning_style"],
                    int(school.get("enabled", True)),
                ),
            )
            school_id = connection.execute("SELECT id FROM schools WHERE code = ?", (school["code"],)).fetchone()[0]
            for key, value in school.get("rules", {}).items():
                connection.execute(
                    """
                    INSERT OR REPLACE INTO school_rules (
                        id, school_id, rule_key, rule_value_json
                    )
                    VALUES (
                        COALESCE((SELECT id FROM school_rules WHERE school_id = ? AND rule_key = ?), NULL),
                        ?, ?, ?
                    )
                    """,
                    (school_id, key, school_id, key, json.dumps(value, ensure_ascii=False)),
                )
        connection.commit()
    HexagramRepository(database).rebuild_search_index()


def build_container(project_root: Path | None = None) -> AppContainer:
    actual_root = project_root or Path(__file__).resolve().parents[2]
    paths = AppPaths.build(actual_root)
    paths.data_dir.mkdir(parents=True, exist_ok=True)
    paths.export_dir.mkdir(parents=True, exist_ok=True)
    configure_logging(paths.log_path)
    database = Database(paths.database_path)
    database.initialize()
    settings_repository = SettingsRepository(database, paths)
    settings_repository.ensure_defaults()
    seed_database(database, paths)

    hexagram_repository = HexagramRepository(database)
    school_repository = SchoolRepository(database)
    session_repository = SessionRepository(database)
    favorite_repository = FavoriteRepository(database)
    exporter = SessionExporter(paths.export_dir)
    casting_engine = CastingEngine()
    interpretation_engine = InterpretationEngine()

    return AppContainer(
        paths=paths,
        database=database,
        settings_repository=settings_repository,
        hexagram_repository=hexagram_repository,
        school_repository=school_repository,
        session_repository=session_repository,
        favorite_repository=favorite_repository,
        dashboard_use_case=DashboardUseCase(settings_repository, session_repository, favorite_repository, hexagram_repository),
        diagnostics_use_case=DiagnosticsUseCase(settings_repository, hexagram_repository),
        divination_use_case=PerformDivinationUseCase(
            casting_engine,
            interpretation_engine,
            hexagram_repository,
            school_repository,
            session_repository,
        ),
        search_use_case=SearchClassicsUseCase(hexagram_repository),
        session_use_case=SessionUseCase(session_repository, favorite_repository, exporter),
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed-only", action="store_true")
    args = parser.parse_args()
    container = build_container()
    if args.seed_only:
        print(f"Seed 完成：{container.paths.database_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

