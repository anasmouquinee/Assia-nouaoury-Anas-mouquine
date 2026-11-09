# Script d'installation de l'environnement virtuel pour Windows PowerShell
Write-Host "Initialisation de l'environnement virtuel Python..." -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    python -m venv .venv
    Write-Host "Environnement .venv créé." -ForegroundColor Green
} else {
    Write-Host "Environnement .venv existant." -ForegroundColor Yellow
}

Write-Host "Activation et installation des dépendances..." -ForegroundColor Cyan
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host "Vérification du diagnostic..." -ForegroundColor Cyan
& .\.venv\Scripts\python.exe scripts/check_setup.py

