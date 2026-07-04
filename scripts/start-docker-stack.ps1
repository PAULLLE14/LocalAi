$ErrorActionPreference = "Stop"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Error "Docker wurde nicht gefunden. Bitte zuerst WSL2 + Docker Desktop installieren (siehe docs/DOCKER_SETUP.md)."
    exit 1
}

Push-Location "$PSScriptRoot\..\docker"
docker compose up -d
Pop-Location

Write-Host "Open WebUI:  http://localhost:3000"
Write-Host "n8n:         http://localhost:5678"
