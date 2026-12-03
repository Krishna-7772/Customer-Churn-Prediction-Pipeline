param([switch]$InstallExtensions = $true)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Setting up Customer Churn Prediction Pipeline..." -ForegroundColor Cyan

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    py -3.10 -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m pip install jupyter ipykernel
& .\.venv\Scripts\python.exe -m ipykernel install --user --name churn-pipeline --display-name "Python (Churn Pipeline)"

if ($InstallExtensions) {
    if (Get-Command code -ErrorAction SilentlyContinue) {
        code --install-extension ms-python.python --force
        code --install-extension ms-toolsai.jupyter --force
        code --install-extension ms-toolsai.jupyter-keymap --force
        code --install-extension ms-toolsai.jupyter-renderers --force
    }
}

Write-Host "Setup complete." -ForegroundColor Green
Write-Host "Open Customer_Churn_Pipeline.ipynb in VS Code to explore the project."
Write-Host "Run .\run_app.ps1 to open the web app."
