# Run the Hawk demo server
# Usage: .\run.ps1

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path

# Install Python dependencies if needed
if (-not (python -c "import fastapi" 2>$null; $?)) {
    Write-Host "Installing Python dependencies..."
    pip install -r "$root\requirements.txt"
}

Write-Host "Starting Hawk server at http://localhost:8000"
$env:PYTHONPATH = "$root\src"
uvicorn server:app --reload --app-dir "$root"
