$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "Create and activate a Python 3.12+ virtual environment, then install with: pip install -e '.[dev]'"
}

& ".venv\Scripts\python.exe" -m pytest
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& ".venv\Scripts\python.exe" -m enterprise_optimizer_demo validate
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& ".venv\Scripts\python.exe" -m enterprise_optimizer_demo demo
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

