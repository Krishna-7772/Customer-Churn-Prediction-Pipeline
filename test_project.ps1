$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    py -3.10 -m venv .venv
}

Write-Host "Installing dependencies..." -ForegroundColor Cyan
& $venvPython -m pip install -r requirements.txt

Write-Host "Running automated tests..." -ForegroundColor Cyan
& $venvPython -m pytest
if ($LASTEXITCODE -ne 0) { throw "Automated tests failed." }

Write-Host "Downloading dataset if needed..." -ForegroundColor Cyan
& $venvPython -m src.download_data

Write-Host "Training and evaluating models..." -ForegroundColor Cyan
& $venvPython -m src.train

Write-Host "Starting temporary API server..." -ForegroundColor Cyan
$server = Start-Process -FilePath $venvPython -ArgumentList "-m", "uvicorn", "src.api:app", "--host", "127.0.0.1", "--port", "8000" -PassThru
Start-Sleep -Seconds 3

try {
    $health = & $venvPython -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health').read().decode())"
    Write-Host "Health response: $health" -ForegroundColor Green

    $predictionCode = @'
import urllib.request
import json
payload = {"gender":"Female","SeniorCitizen":0,"Partner":"Yes","Dependents":"No","tenure":12,"PhoneService":"Yes","MultipleLines":"No","InternetService":"Fiber optic","OnlineSecurity":"No","OnlineBackup":"Yes","DeviceProtection":"No","TechSupport":"No","StreamingTV":"Yes","StreamingMovies":"No","Contract":"Month-to-month","PaperlessBilling":"Yes","PaymentMethod":"Electronic check","MonthlyCharges":85.0,"TotalCharges":1020.0}
req = urllib.request.Request("http://127.0.0.1:8000/predict", data=json.dumps(payload).encode(), headers={"Content-Type":"application/json"}, method="POST")
print(urllib.request.urlopen(req).read().decode())
'@
    $predictionCode | & $venvPython -
}
finally {
    if ($null -ne $server -and -not $server.HasExited) {
        Stop-Process -Id $server.Id -Force
    }
}

Write-Host "ALL PROJECT CHECKS COMPLETED" -ForegroundColor Green
