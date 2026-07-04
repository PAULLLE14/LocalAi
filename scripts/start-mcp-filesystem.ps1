param(
    [string]$RootPath = "c:\\Local AI"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
    throw "npx wurde nicht gefunden. Bitte zuerst ./scripts/install-deps.ps1 ausfuehren."
}

if (-not (Test-Path $RootPath)) {
    throw "Pfad existiert nicht: $RootPath"
}

Write-Host "Starte MCP Filesystem Server fuer: $RootPath"
npx -y @modelcontextprotocol/server-filesystem "$RootPath"
