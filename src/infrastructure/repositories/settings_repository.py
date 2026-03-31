from __future__ import annotations

import json
import sqlite3
import sys


DEFAULT_SETTINGS = {
    "default_school": "jingdian",
    "default_casting_method": "coin",
    "font_scale": 100,
    "theme_mode": "light",
    "show_original": True,
    "show_plain": True,
    "show_steps": True,
    "export_dir": "data/exports",
    "show_onboarding": True,
    "first_launch_done": False,
    "show_advanced": False,
}


class SettingsRepository:
    def __init__(self, database, app_paths) -> None:
        self._database = database
        self._app_paths = app_paths

    def ensure_defaults(self) -> None:
        with self._database.connect() as connection:
            for key, value in DEFAULT_SETTINGS.items():
                connection.execute(
                    "INSERT OR IGNORE INTO app_settings (key, value_json) VALUES (?, ?)",
                    (key, json.dumps(value, ensure_ascii=False)),
                )
            connection.commit()
        self._write_snapshot()

    def get_value(self, key: str, fallback=None):
        with self._database.connect() as connection:
            row = connection.execute("SELECT value_json FROM app_settings WHERE key = ?", (key,)).fetchone()
        if row is None:
            return fallback
        return json.loads(row["value_json"])

    def set_value(self, key: str, value) -> None:
        with self._database.connect() as connection:
            connection.execute(
                """
                INSERT INTO app_settings (key, value_json, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json, updated_at = CURRENT_TIMESTAMP
                """,
                (key, json.dumps(value, ensure_ascii=False)),
            )
            connection.commit()
        self._write_snapshot()

    def list_all(self) -> dict[str, object]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT key, value_json FROM app_settings ORDER BY key").fetchall()
        return {row["key"]: json.loads(row["value_json"]) for row in rows}

    def runtime_info(self) -> dict[str, str]:
        return {
            "app_version": "0.1.0",
            "python_version": sys.version.split()[0],
            "sqlite_version": sqlite3.sqlite_version,
            "database_path": str(self._app_paths.database_path),
            "settings_path": str(self._app_paths.settings_path),
            "log_path": str(self._app_paths.log_path),
            "build_time": "2026-03-31",
        }

    def _write_snapshot(self) -> None:
        self._app_paths.settings_path.parent.mkdir(parents=True, exist_ok=True)
        self._app_paths.settings_path.write_text(
            json.dumps(self.list_all(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
