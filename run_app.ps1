$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    py -3.10 -m venv .venv
}

Write-Host "Starting Customer Churn Prediction Web App..." -ForegroundColor Cyan
Start-Process "http://127.0.0.1:8000/"
& $venvPython -m uvicorn src.api:app --host 127.0.0.1 --port 8000
