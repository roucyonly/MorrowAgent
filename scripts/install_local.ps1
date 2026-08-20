$ErrorActionPreference = "Stop"

Set-Location (Split-Path -Parent $PSScriptRoot)

python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

if (-not (Test-Path .env)) {
    Copy-Item config.example.env .env
    Write-Host "Created .env. Fill OSS settings before starting the collector."
}

Write-Host "Local setup complete."
Write-Host "Test with: `$env:PYTHONPATH = 'src'; .\.venv\Scripts\python.exe -m myhealth.local_agent --once --dry-run"
