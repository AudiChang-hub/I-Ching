from __future__ import annotations

from pathlib import Path

import pytest

from app.bootstrap import build_container


@pytest.fixture()
def container():
    project_root = Path(__file__).resolve().parents[1]
    app_container = build_container(project_root)
    app_container.settings_repository.set_value("show_onboarding", False)
    app_container.settings_repository.set_value("first_launch_done", True)
    with app_container.database.connect() as connection:
        connection.execute("DELETE FROM notes")
        connection.execute("DELETE FROM favorites")
        connection.execute("DELETE FROM divination_sessions")
        connection.commit()
    return app_container

