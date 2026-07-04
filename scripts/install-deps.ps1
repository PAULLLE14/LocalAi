param(
    [switch]$IncludeDocker
)

$ErrorActionPreference = "Stop"

function Ensure-Winget {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "winget wurde nicht gefunden. Bitte App Installer aus dem Microsoft Store installieren."
    }
}

function Install-IfMissing {
    param(
        [Parameter(Mandatory = $true)][string]$Id,
        [Parameter(Mandatory = $true)][string]$Name
    )

    $found = winget list --id $Id --exact 2>$null
    if ($LASTEXITCODE -eq 0 -and $found) {
        Write-Host "[OK] $Name bereits installiert ($Id)"
        return
    }

    Write-Host "[INSTALL] $Name ($Id)"
    winget install --id $Id --exact --accept-source-agreements --accept-package-agreements
}

Ensure-Winget

Install-IfMissing -Id "Ollama.Ollama" -Name "Ollama"
Install-IfMissing -Id "OpenJS.NodeJS.LTS" -Name "Node.js LTS"
Install-IfMissing -Id "Git.Git" -Name "Git"

if ($IncludeDocker) {
    Install-IfMissing -Id "Docker.DockerDesktop" -Name "Docker Desktop"
}

Write-Host "Fertig. Starte ggf. VS Code/Terminal neu, damit PATH-Aenderungen greifen."
