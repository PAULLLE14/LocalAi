$ErrorActionPreference = "Stop"

if (-not (Get-Command npx -ErrorAction SilentlyContinue)) {
    throw "npx wurde nicht gefunden. Bitte zuerst ./scripts/install-deps.ps1 ausfuehren."
}

if (-not $env:GITHUB_TOKEN) {
    throw "GITHUB_TOKEN ist nicht gesetzt. Beispiel: $env:GITHUB_TOKEN='ghp_xxx'"
}

Write-Host "Starte MCP GitHub Server..."
npx -y @modelcontextprotocol/server-github
