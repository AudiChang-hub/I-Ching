$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
python -m app.bootstrap --seed-only
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
