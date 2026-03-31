$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
python -m app.main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
