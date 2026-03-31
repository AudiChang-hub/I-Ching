$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"
python -m compileall src tests
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
