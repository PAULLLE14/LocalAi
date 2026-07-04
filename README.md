# Local AI Workspace (Windows)

Dieses Setup erstellt eine aufgeraeumte lokale AI-Umgebung fuer:
- lokale Coding-Modelle (Ollama)
- Obsidian-Integration
- MCP-Server und Agent-Workflows
- parallele Nutzung mit GitHub Copilot und Claude

## 1) Architekturueberblick
- `scripts/`: Installations- und Startskripte
- `config/mcp/`: MCP-Server-Konfigurationen
- `config/continue/`: Continue-Extension-Konfiguration fuer VS Code
- `obsidian/`: Obsidian-Setup und Templates
- `agents/`: Agent-Workflows und Betriebsanleitungen
- `docs/`: Hardware-/Modellentscheidungen

## 2) Empfohlenes Kern-Setup
1. Ollama lokal installieren
2. Modelle laden (14B + 7B + Reasoning)
3. Continue in VS Code fuer lokale Modelle aktivieren
4. MCP-Server (filesystem, github) anbinden
5. Obsidian per Plugin mit Ollama/OpenAI-kompatiblem Endpoint verbinden

## 3) Schnellstart
In PowerShell im Ordner `c:\Local AI`:

```powershell
Set-ExecutionPolicy -Scope Process Bypass -Force
./scripts/install-deps.ps1
./scripts/pull-models.ps1 -Profile Standard
./scripts/start-ollama.ps1
```

Dann:
1. VS Code Extension `Continue` installieren
2. `config/continue/config.yaml` nach `%USERPROFILE%\.continue\config.yaml` kopieren
3. `scripts/start-mcp-filesystem.ps1` starten
4. Optional: `scripts/start-mcp-github.ps1` mit `GITHUB_TOKEN`

## 4) Copilot + Claude Pro sinnvoll einbinden
- GitHub Copilot: direkt in VS Code fuer schnelle Inline-Vervollstaendigung und Chat.
- Lokale AI (Continue + Ollama): fuer privacy-fokussierte Arbeit und eigene Agent-Flows.
- Claude Pro: gut fuer strategische Planung und Long-Context-Arbeit in der Claude-App/Web.

Hinweis: Claude Pro ist nicht automatisch identisch mit Anthropic API-Zugang. Fuer API-basierte direkte Tool-Integration wird i.d.R. ein API-Key benoetigt.

## 5) Obsidian
Vault liegt unter `Vault/` (Projekte/Studium/Wissen/Agenten-Logs), Plugins
Local REST API + Smart Connections sind vorinstalliert. Details: `obsidian/README.md`.

## 6) MCP und Agenten
Aktive Config: `.mcp.json` im Projekt-Root (filesystem, github, obsidian,
brave-search, fetch, sqlite). Details: `config/mcp/README.md` und `agents/README.md`.

## 7) Open WebUI + n8n (Docker)
Vorbereitet in `docker/docker-compose.yml`, braucht WSL2 + Docker Desktop
(manuell zu installieren, Admin-Rechte nötig). Siehe `docs/DOCKER_SETUP.md`.

## 8) Status & Monitoring
- Gesamtstatus: `docs/STATUS_2026-07-04.md`
- Architektur-Diagramm: `Vault/Wissen/Architektur.md`
- Ressourcen (VRAM/RAM): `.\scripts\monitor-resources.ps1`
- Vollcheck: `.\scripts\doctor.ps1`

## 9) Cortex Dashboard (Kommandozentrale)
Eine zentrale Oberflaeche statt 5 einzelner Fenster: **http://localhost:8090**
- Live-Status aller Dienste (Ollama, Open WebUI, n8n, Image Studio, Vault)
- Effizienz-Charts (VRAM/RAM/GPU)
- Second-Brain-Wachstum auf einen Blick
- Quick-Links zu allen Diensten

Start: `.\scripts\start-cortex-dashboard.ps1` (Teil von `start-all.ps1`)

## 10) Bildgenerierung
SD-Turbo als schlanker eigener Docker-Service (`docker/sd-service/`),
A1111-kompatible API, in Open WebUI unter "Bilder erstellen" nutzbar.
Details: `Vault/Wissen/Architektur.md`

## 11) Second Brain Auto-Growth
Windows Scheduled Task `Cortex-SecondBrain-Growth` laesst den Vault automatisch
wachsen (alle 6h): neue Claude-Code-Sessions, Desktop-Projekt-READMEs,
Ressourcen-Trend. Kein Zutun noetig.
