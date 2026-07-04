param(
    [switch]$PullModels,
    [ValidateSet("Fast", "Standard", "Heavy")]
    [string]$ModelProfile = "Standard",
    [string]$WorkspacePath = "c:\\Local AI"
)

$ErrorActionPreference = "Stop"

Write-Host "[1/6] Installiere Kern-Tools..."
Set-ExecutionPolicy -Scope Process Bypass -Force
& "$WorkspacePath\scripts\install-deps.ps1"

Write-Host "[2/6] Installiere Continue Extension..."
if (Get-Command code -ErrorAction SilentlyContinue) {
    code --install-extension continue.continue --force | Out-Null
} else {
    Write-Warning "VS Code CLI 'code' nicht gefunden. Continue bitte manuell installieren."
}

Write-Host "[3/6] Installiere Claude Desktop und Obsidian..."
winget install --id Anthropic.Claude --exact --accept-source-agreements --accept-package-agreements --silent
winget install --id Obsidian.Obsidian --exact --accept-source-agreements --accept-package-agreements --silent

Write-Host "[4/6] Setze Continue Konfiguration..."
$continueDir = Join-Path $env:USERPROFILE ".continue"
if (-not (Test-Path $continueDir)) {
    New-Item -ItemType Directory -Path $continueDir | Out-Null
}
Copy-Item "$WorkspacePath\config\continue\config.yaml" "$continueDir\config.yaml" -Force

Write-Host "[5/6] Setze Claude MCP Konfiguration..."
$claudeDir = Join-Path $env:APPDATA "Claude"
if (-not (Test-Path $claudeDir)) {
    New-Item -ItemType Directory -Path $claudeDir | Out-Null
}
Copy-Item "$WorkspacePath\config\mcp\claude_desktop_config.example.json" "$claudeDir\claude_desktop_config.json" -Force

if ($PullModels) {
    Write-Host "[6/6] Lade Modelle ($ModelProfile)..."
    & "$WorkspacePath\scripts\pull-models.ps1" -Profile $ModelProfile
} else {
    Write-Host "[6/6] Modell-Download uebersprungen (nutze -PullModels)."
}

Write-Host "Fertig. Starte jetzt: $WorkspacePath\scripts\start-all.ps1"
