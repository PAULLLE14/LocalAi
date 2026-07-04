# Cortex: Gesamtübersicht

Vollständige Dokumentation des Setups von einem lokalen KI-Agenten-Workspace
hin zu **Cortex** — einer eigenen Kommandozentrale für lokale + Cloud-KI.
Stand: 2026-07-04.

---

## 1. Ausgangslage & Ziel

Ziel war ein lokaler KI-Agent parallel zu Claude Pro (Claude Code/Desktop) und
GitHub Copilot — kein Ersatz, sondern Ergänzung. Zentrale Datenquelle: eine
Obsidian Vault als gemeinsames "Second Brain" für alle Agenten.

Hardware: RTX 4070 SUPER (12 GB VRAM), 15,8 GB System-RAM — ein wichtiger
Faktor, der im Verlauf zu einem echten Vorfall geführt hat (siehe Abschnitt 5).

---

## 2. Basis-Setup

- **Ollama** als lokaler Model-Server (Port 11434), Modelle:
  `qwen2.5-coder:14b`, `qwen2.5-coder:7b`, `deepseek-r1:8b`, `nomic-embed-text`
- **Continue** (VS Code Extension) für lokale Modelle im Editor
- **MCP-Server-Layer** über `.mcp.json` im Projekt-Root (projekt-scoped,
  von Claude Code automatisch erkannt): `filesystem`, `github`, `obsidian`,
  `brave-search`, `fetch`, `sqlite`
- Wichtige Erkenntnis: Die klassische `claude_desktop_config.json` wird von
  der aktuellen Claude-Code-Desktop-App **nicht mehr** für MCP genutzt (neues
  Schema für allgemeine App-Einstellungen) — `.mcp.json` ist der richtige Weg.
- Secrets (`GITHUB_TOKEN`, `OBSIDIAN_API_KEY`, `BRAVE_API_KEY`) laufen über
  echte Windows-Umgebungsvariablen (User-Scope), referenziert per `${VAR}`
  in `.mcp.json` — nicht direkt aus `.env` (die nur als lokale Referenz dient).

## 3. Obsidian Vault ("Second Brain")

Struktur: `Projekte/`, `Studium/`, `Wissen/`, `Agenten-Logs/`.

- Plugins **Local REST API** und **Smart Connections** direkt als Dateien
  installiert (Release-Assets von GitHub), inkl. vorkonfiguriertem API-Key
  für die REST-API, damit MCP sofort funktioniert.
- Smart Connections nutzt Ollama (`http://localhost:11434/v1`) für lokales
  RAG direkt in Obsidian.

## 4. Verlaufs-Import: die komplette KI-Historie an einem Ort

Zwei eigene Python-Skripte (`scripts/export-claude-sessions.py`,
`scripts/export-claude-ai-history.py`) wandeln Rohdaten in verlinkte
Markdown-Notizen im Vault um:

- **Claude Code Sessions** (`~/.claude/projects/**/*.jsonl`) → einzelne
  Notizen pro Session, automatisch nach Projekt sortiert (per `cwd`-Feld,
  nicht per verschlüsseltem Ordnernamen — wichtiger Bugfix währenddessen)
- **Claude.ai Datenexport** (ZIP mit `conversations.json`) → 214 historische
  Konversationen als Notizen mit Zusammenfassung + vollem Transkript
- Ein **SessionEnd-Hook** (`~/.claude/settings.json`) exportiert ab sofort
  automatisch jede neue Claude-Code-Session — kein manueller Schritt mehr.
- Ein **Windows Scheduled Task** (`Cortex-SecondBrain-Growth`, alle 6h)
  zieht zusätzlich Sessions nach, spiegelt READMEs aus Desktop-Projektordnern
  nach `Vault/Projekte/` und loggt einen Ressourcen-Trend — das Second Brain
  wächst dadurch von selbst.

**Wichtiger Windows-Stolperstein:** Ein Titel mit `:` im Dateinamen erzeugte
über NTFS Alternate Data Streams eine leere 0-Byte-Datei (der Doppelpunkt
wird als Stream-Trenner interpretiert). Fix: ungültige Windows-Zeichen
(`<>:"/\|?*`) im generierten Dateinamen sanitizen.

## 5. Docker-Stack: Open WebUI + n8n + Image Studio

`docker/docker-compose.yml` mit drei Services:
- **open-webui** (Port 3000) — Chat-Gateway für alle lokalen Modelle
- **n8n** (Port 5678) — Automatisierung, Vault als Volume gemountet
- **sd-api** (Port 7860) — eigener schlanker Bildgenerierungs-Service
  (siehe Abschnitt 7)

**Vorfall & Fix (RAM):** Beim ersten Docker-Image-Download hat sich WSL2 den
gesamten System-RAM genommen (15,6 / 15,8 GB) — der PC hat angefangen zu
swappen und zu laggen. Fix: WSL sauber neu gestartet + dauerhaftes **4GB-Limit**
in `%USERPROFILE%\.wslconfig` gesetzt.

**Vorfall & Fix (Docker-Crash):** Nach einem harten Shutdown blieben kaputte
Unix-Socket-Dateien in `%LOCALAPPDATA%\Docker\run` zurück (Windows konnte sie
nicht direkt löschen: "The filename, directory name, or volume label syntax
is incorrect"). Fix: Robocopy-Mirror-Trick (leeres Verzeichnis über die
kaputten Dateien spiegeln), danach normales Löschen möglich.

## 6. Bugfix: Halluzinierte Tool-Calls

Open WebUI hatte automatisch "Native Function Calling" für tool-fähige
Ollama-Modelle aktiviert, obwohl keine Tools registriert waren — kleinere
Modelle (`qwen2.5-coder:7b`) haben sich daraufhin bei einfachen Fragen einen
Fake-Tool-Call ausgedacht (`{"name":"get_note", ...}`).

Fix (direkt in der Open-WebUI-SQLite-DB, `webui.db`, via `docker exec`):
- Explizite Modell-Einträge mit `function_calling: "default"` statt "native"
- Einheitlicher Cortex-System-Prompt für alle drei Modelle
- Task-Modell (Titel-/Tag-Generierung) auf `qwen2.5-coder:7b` gesetzt statt
  aus Versehen auf das Embedding-Modell

## 7. Bildgenerierung: Image Studio

Eigener, schlanker Docker-Service (`docker/sd-service/`) statt der schweren
Automatic1111-WebUI — nur eine minimale FastAPI-App, die die relevanten
A1111-API-Endpunkte (`/sdapi/v1/txt2img` etc.) nachbildet, damit Open WebUI
es ohne Anpassung als "Automatic1111"-Backend erkennt.

Modell: **SD-Turbo** (destilliert, 1–4 Schritte, ~2 GB VRAM, Testbild in
2 Sekunden generiert). GPU-Passthrough über `docker run --gpus all` /
Compose `deploy.resources.reservations.devices` (nvidia-Runtime).

Wurde auch genutzt, um die 6 Agent-Icons im Dashboard selbst zu generieren.

## 8. Cortex Dashboard — die Kommandozentrale

`dashboard/` — ein eigenständiger Python/FastAPI-Server (nativ auf dem Host,
nicht im Container, für direkten Zugriff auf GPU/Docker/Dateisystem), Port
8090. Ersetzt "5 offene Fenster" durch eine zentrale Oberfläche:

- **Quicklaunch**: ein Klick zu Chat, Automatisierung, Second Brain, Bildgen
- **Agenten-Übersicht**: 6 gleich große Karten (Ollama Core, Open WebUI,
  n8n, Image Studio, Second Brain, Claude Code) mit echten Live-Daten und
  eigens generierten Icons
- **Effizienz-Charts**: VRAM/RAM/GPU-Auslastung, rollierendes 5-Minuten-Fenster
- **Second-Brain-Wachstum**: Notizen-Zähler, letzter Import

### Design-Iteration: weg vom "generischen KI-Look"

Erste Version wirkte trotz technischer Solidität "typisch KI-generiert"
(Purple/Cyan-Gradient, Glassmorphism auf jeder Karte, Emoji-Icons, riesige
zentrierte Gradient-Zahlen). Nach Rücksprache und Prinzipien aus
[ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
überarbeitet:

| Vorher | Nachher |
|---|---|
| Purple→Cyan-Gradient überall | Ein Akzent (warmes Kupfer), keine Gradients |
| Glassmorphism (blur) auf jeder Karte | Flache Panels, 1px-Trennlinien |
| Emoji als Icons | Echte SVG-Line-Icons |
| Gradient-Clip-Text-Titel | Solide Farbe + schmaler Akzent-Strich |
| Riesige zentrierte Zahlen-Boxen | Editorial-Zeile: Zahl + Label inline |
| Uniformes 4-Spalten-Grid mit Lücke | Sauberes 3-Spalten-Grid, 6 Karten, keine Lücke |
| Inter überall | Monospace für Daten, System-Sans für Fließtext |

Zusätzlich: Offline-Dienste zeigen sichtbar "OFFLINE" (rot, deaktiviert),
ein Klick zeigt eine Toast-Meldung statt eines toten Links.

## 9. Aufgabenteilung (Endzustand)

- **GitHub Copilot**: Inline-Vervollständigung im Editor (VS Code)
- **Cortex / Ollama (lokal)**: Alltagsfragen, Bildgenerierung, Automatisierung,
  privacy-sensible Tasks, gebündelt im Dashboard
- **Claude Code/Desktop (Cloud)**: komplexe Architektur, langer Kontext,
  tiefes Debugging — gleicher Vault, gleiches `.mcp.json`, jetzt auch als
  eigene Karte im Dashboard sichtbar (Sessions/letzter Lauf)

## 10. Offene Punkte

1. GitHub Copilot Extension in VS Code installieren
2. `BRAVE_API_KEY` eintragen, falls Web-Suche via MCP gewünscht
3. Bei Bedarf: größeres Bildgenerierungs-Modell (mehr VRAM/Zeit nötig)

---

## Repo-Hinweis

Dieses Repository enthält das **Tooling** (Skripte, Dashboard, Docker-Setup,
Konfigurationen, Dokumentation) — bewusst **ohne** den persönlichen Obsidian
Vault (`Vault/`) und ohne Secrets (`.env`). Siehe `.gitignore`.
