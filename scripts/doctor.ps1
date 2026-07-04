$ErrorActionPreference = "Continue"

Write-Host "== Local AI Doctor =="

function Check-Cmd {
    param([string]$Name)
    if (Get-Command $Name -ErrorAction SilentlyContinue) {
        Write-Host "[OK] $Name gefunden"
    } else {
        Write-Host "[MISS] $Name nicht gefunden"
    }
}

Check-Cmd -Name "ollama"
Check-Cmd -Name "node"
Check-Cmd -Name "npx"
Check-Cmd -Name "git"
Check-Cmd -Name "docker"
Check-Cmd -Name "wsl"

function Resolve-Ollama {
    $cmd = Get-Command ollama -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }

    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe",
        "$env:USERPROFILE\AppData\Local\Programs\Ollama\ollama.exe",
        "C:\Program Files\Ollama\ollama.exe"
    )

    foreach ($path in $candidates) {
        if (Test-Path $path) { return $path }
    }

    return $null
}

$ollama = Resolve-Ollama
if ($ollama) {
    Write-Host "`n== Ollama Modelle =="
    & $ollama list

    Write-Host "`n== Ollama Server-Status =="
    try {
        $r = Invoke-RestMethod -Uri "http://localhost:11434/api/version" -TimeoutSec 3
        Write-Host "[OK] Ollama Server laeuft (Version $($r.version))"
    } catch {
        Write-Host "[MISS] Ollama Server nicht erreichbar. Starte mit ./scripts/start-ollama.ps1"
    }
}

Write-Host "`n== Umgebungsvariablen =="
foreach ($v in @("GITHUB_TOKEN", "OBSIDIAN_API_KEY", "BRAVE_API_KEY")) {
    $val = [Environment]::GetEnvironmentVariable($v, "User")
    if ($val) {
        Write-Host "[OK] $v gesetzt"
    } else {
        Write-Host "[MISS] $v nicht gesetzt"
    }
}

Write-Host "`n== Obsidian Local REST API =="
try {
    Invoke-RestMethod -Uri "https://127.0.0.1:27124/" -SkipCertificateCheck -TimeoutSec 2 -ErrorAction Stop | Out-Null
    Write-Host "[OK] Local REST API erreichbar (Obsidian muss dafuer geoeffnet sein)"
} catch {
    Write-Host "[INFO] Local REST API nicht erreichbar - Obsidian mit Vault oeffnen und Plugin aktivieren"
}

Write-Host "`n== Docker =="
if (Get-Command docker -ErrorAction SilentlyContinue) {
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>$null
} else {
    Write-Host "[INFO] Docker nicht installiert - siehe docs/DOCKER_SETUP.md fuer Open WebUI + n8n"
}

Write-Host "`nWenn etwas fehlt: ./scripts/install-deps.ps1 ausfuehren."
