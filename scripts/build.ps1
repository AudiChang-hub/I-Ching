$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
python -m PyInstaller iching_master_offline.spec --noconfirm
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
