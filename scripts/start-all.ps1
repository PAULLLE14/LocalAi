param(
    [string]$WorkspacePath = "c:\\Local AI",
    [switch]$WithGithubMcp,
    [switch]$WithDocker
)

$ErrorActionPreference = "Stop"

$pwsh = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"

# Start Ollama server in dedicated window
Start-Process -FilePath $pwsh -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "cd '$WorkspacePath'; .\\scripts\\start-ollama.ps1"

# Start filesystem MCP server in dedicated window
Start-Process -FilePath $pwsh -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "cd '$WorkspacePath'; .\\scripts\\start-mcp-filesystem.ps1"

if ($WithGithubMcp) {
    Start-Process -FilePath $pwsh -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", "cd '$WorkspacePath'; .\\scripts\\start-mcp-github.ps1"
}

if ($WithDocker) {
    if (Get-Command docker -ErrorAction SilentlyContinue) {
        & "$WorkspacePath\scripts\start-docker-stack.ps1"
    } else {
        Write-Warning "Docker nicht gefunden - siehe docs/DOCKER_SETUP.md"
    }
}

# Cortex Dashboard starten (idempotent, prueft selbst ob schon aktiv)
& "$WorkspacePath\scripts\start-cortex-dashboard.ps1"

Write-Host "Gestartet: Ollama + Filesystem MCP + Cortex Dashboard (http://localhost:8090)"
if ($WithGithubMcp) {
    Write-Host "Gestartet: GitHub MCP"
}
if ($WithDocker) {
    Write-Host "Gestartet (falls Docker vorhanden): Open WebUI + n8n + Image Studio"
}
Write-Host "Jetzt kannst du in VS Code Continue und in Claude Code MCP (.mcp.json) nutzen."
