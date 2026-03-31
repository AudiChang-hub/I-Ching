# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

root = Path.cwd().resolve()

a = Analysis(
    ["src/app/main.py"],
    pathex=[str(root / "src")],
    binaries=[],
    datas=[
        (str(root / "src" / "ui" / "styles"), "ui/styles"),
        (str(root / "src" / "ui" / "resources"), "ui/resources"),
        (str(root / "data" / "seed"), "data/seed"),
    ],
    hiddenimports=["PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets", "PySide6.QtSvg"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="IChingMasterOffline",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    name="IChingMasterOffline",
)
