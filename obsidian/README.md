# Obsidian + Local AI

## Vault-Standort
`c:\Local AI\Vault` — in Obsidian als bestehenden Vault öffnen ("Open folder as vault").

## Ziel
In Obsidian lokale AI fuer Zusammenfassungen, Notiz-Refactoring und Brainstorming nutzen,
und den Vault gleichzeitig per MCP fuer alle Agenten (lokal + Claude) zugaenglich machen.

## Vault-Struktur
```
Vault/
├── Projekte/       ← ESP32, Cocktailmaschine, FinanzTracker, PV-Anlage, ...
├── Studium/        ← DHBW Module, Pruefungsvorbereitung
├── Wissen/         ← Dauerhafte Notizen, Konzepte
└── Agenten-Logs/   ← Was Agenten automatisch abgelegt haben, zur Kontrolle
```

## Plugins (bereits als Dateien im Vault vorbereitet)
Beim ersten Oeffnen des Vaults zeigt Obsidian einen Sicherheitshinweis fuer
Community-Plugins ("Restricted Mode") — das ist Absicht und muss von dir bestaetigt werden:
1. Einstellungen → Community-Plugins → "Turn on community plugins"
2. Beide bereits installierten Plugins aktivieren:
   - **Local REST API** (fuer MCP-Zugriff durch alle Agenten)
   - **Smart Connections** (lokales RAG direkt in Obsidian)

### Local REST API
- Ist bereits vorkonfiguriert mit einem generierten API-Key (`Vault/.obsidian/plugins/obsidian-local-rest-api/data.json`)
- Port: `27123` (nur localhost gebunden)
- Der gleiche Key steht in `c:\Local AI\.env` als `OBSIDIAN_API_KEY`
- **Wichtig:** Damit der MCP-Server (`.mcp.json`) den Key nutzen kann, muss er als
  echte Windows-Umgebungsvariable gesetzt sein (einmalig, im eigenen Terminal ausfuehren):
  ```powershell
  [Environment]::SetEnvironmentVariable("OBSIDIAN_API_KEY", "<dein-generierter-key-aus-data.json>", "User")
  ```
  Danach Claude Code / Terminal neu starten, damit die Variable geladen wird.

### Smart Connections (lokales RAG)
- Provider: Custom / OpenAI-compatible
- Base URL: `http://localhost:11434/v1`
- API Key: `ollama` (Platzhalter, Ollama prueft ihn nicht)
- Chat-Modell: `qwen2.5-coder:14b`
- Embedding-Modell: `nomic-embed-text` (noch laden: `ollama pull nomic-embed-text`)

## Vorbereitung
1. `./scripts/start-ollama.ps1` (oder bereits laufender Ollama-Dienst pruefen: `ollama list`)
2. Vault in Obsidian oeffnen, Community-Plugins aktivieren (siehe oben)
3. `.mcp.json` im Projekt-Root wird von Claude Code automatisch erkannt (Freigabe-Dialog bestaetigen)

## Sinnvolle Templates
- Siehe `obsidian/TEMPLATES.md`
