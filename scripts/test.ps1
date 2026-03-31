$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
pytest
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
