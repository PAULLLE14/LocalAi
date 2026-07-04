# MCP Konfiguration

## Aktive Konfiguration (Claude Code / Claude Code Desktop)
Die tatsaechlich genutzte MCP-Konfiguration liegt im Projekt-Root:
[`c:\Local AI\.mcp.json`](../../.mcp.json)

Claude Code (CLI und Desktop/"Cowork"-App) erkennt `.mcp.json` automatisch
projekt-scoped und fragt beim Oeffnen nach Freigabe. **Wichtig:** Die klassische
`%APPDATA%\Claude\claude_desktop_config.json` wird von der aktuellen App-Version
NICHT mehr fuer MCP-Server genutzt (die Datei hat inzwischen ein anderes Schema
fuer allgemeine App-Einstellungen) — die beiden `.example.json`-Dateien unten
sind daher nur noch als Referenz fuer *andere* Tools relevant, die dieses Format
noch verwenden (z. B. Cline/Roo Code).

Server in `.mcp.json`:
- `filesystem` — Zugriff auf `c:\Local AI`
- `github` — Repos/Issues/PRs (Token aus `.env` / User-Umgebungsvariable `GITHUB_TOKEN`)
- `obsidian` — liest/schreibt den Vault ueber die Local REST API (Port 27123)
- `brave-search` — Web-Suche (Token in `.env` als `BRAVE_API_KEY` noch einzutragen)
- `fetch` — offizieller Python-MCP-Server via `uvx`, kein npm-Paket (Vorsicht:
  das npm-Paket `mcp-server-fetch` ist ein Security-Research-Canary, kein echter Server)
- `sqlite` — lokale Datenbank unter `c:\Local AI\data\local-ai.sqlite`

**Env-Var-Hinweis:** `.mcp.json` referenziert `${GITHUB_TOKEN}` / `${BRAVE_API_KEY}` /
`${OBSIDIAN_API_KEY}` aus echten Windows-Umgebungsvariablen, nicht direkt aus
`.env`. `GITHUB_TOKEN` und `OBSIDIAN_API_KEY` sind bereits als User-Env-Var gesetzt.
Fuer `BRAVE_API_KEY`, sobald vorhanden:
```powershell
[Environment]::SetEnvironmentVariable("BRAVE_API_KEY", "<dein-key>", "User")
```
Danach Terminal/Claude Code neu starten.

## Enthaltene Beispiele (Alt-Format, fuer andere Tools)
- `claude_desktop_config.example.json`
- `cline_mcp_settings.example.json`

## Filesystem Server manuell starten (Standalone, ausserhalb Claude)
```powershell
./scripts/start-mcp-filesystem.ps1
```

## GitHub Server manuell starten (Standalone, ausserhalb Claude)
```powershell
$env:GITHUB_TOKEN='ghp_xxx'
./scripts/start-mcp-github.ps1
```

## Cline/Roo Code
1. Datei aus `cline_mcp_settings.example.json` uebernehmen
2. In die MCP-Settings der Extension einfuegen
3. Extension neu laden
