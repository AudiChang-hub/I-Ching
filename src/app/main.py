from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.bootstrap import build_container
from ui.main_window import MainWindow


def main() -> int:
    container = build_container()
    app = QApplication(sys.argv)
    window = MainWindow(container)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
