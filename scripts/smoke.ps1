$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
$env:QT_QPA_PLATFORM = "offscreen"
pytest tests/ui -q
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
