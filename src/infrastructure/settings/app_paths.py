from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class AppPaths:
    root_dir: Path
    data_dir: Path
    export_dir: Path
    database_path: Path
    log_path: Path
    settings_path: Path
    seed_dir: Path

    @classmethod
    def build(cls, project_root: Path | None = None) -> "AppPaths":
        if project_root is not None:
            root_dir = project_root
        else:
            base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
            root_dir = base / "IChingMasterOffline"
        data_dir = root_dir / "data" / "runtime"
        export_dir = root_dir / "data" / "exports"
        database_path = data_dir / "iching_master.db"
        log_path = data_dir / "logs" / "app.log"
        settings_path = data_dir / "settings.json"
        seed_dir = (project_root or Path(__file__).resolve().parents[3]) / "data" / "seed"
        return cls(root_dir, data_dir, export_dir, database_path, log_path, settings_path, seed_dir)

