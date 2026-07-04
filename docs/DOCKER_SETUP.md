# Docker-Setup (WSL2 + Docker Desktop)

Dieser Schritt konnte nicht automatisch abgeschlossen werden, weil er
Administrator-Rechte braucht (Windows-Feature-Aktivierung). Bitte einmalig
selbst ausfuehren:

## 1) WSL2 installieren
PowerShell **als Administrator** oeffnen (Rechtsklick auf Start -> "Windows PowerShell (Administrator)"):
```powershell
wsl --install
```
Danach **PC neu starten** (wird meist automatisch verlangt).

Nach dem Neustart oeffnet sich ggf. ein Ubuntu-Setup-Fenster (Benutzername/Passwort
fuer die Linux-Distribution) — das kannst du einmal durchklicken oder das Fenster
schliessen, wird fuer Docker Desktop nicht zwingend gebraucht.

## 2) Docker Desktop installieren
Normales (nicht-elevated) Terminal reicht meist, ansonsten auch als Administrator:
```powershell
winget install --id Docker.DockerDesktop --exact --accept-source-agreements --accept-package-agreements
```
Docker Desktop einmal manuell starten, WSL2-Backend bestaetigen (Standard),
warten bis das Wal-Icon in der Taskleiste "Docker Desktop is running" zeigt.

## 3) Stack starten
```powershell
cd "c:\Local AI"
.\scripts\start-docker-stack.ps1
```

Danach erreichbar:
- **Open WebUI** (Chat-Frontend fuer Ollama): http://localhost:3000
- **n8n** (Automatisierung/Workflows): http://localhost:5678

## 4) Open WebUI mit Ollama verbinden
Ist in `docker/docker-compose.yml` bereits vorkonfiguriert
(`OLLAMA_BASE_URL=http://host.docker.internal:11434`). Beim ersten Start von
Open WebUI einen Admin-Account anlegen, danach stehen alle lokalen Modelle
(`qwen2.5-coder:14b`, `qwen2.5-coder:7b`, `deepseek-r1:8b`) automatisch zur Auswahl.

## 5) n8n mit dem Vault verbinden
Der Obsidian-Vault ist in den Container unter `/data/vault` gemountet
(siehe `docker-compose.yml`, Volume `../Vault:/data/vault`). Beispiel-Workflow:
"HTTP-Trigger -> liest Notiz aus /data/vault/Projekte/... -> ruft
`http://host.docker.internal:11434/api/generate` mit Ollama-Modell auf ->
schreibt Zusammenfassung zurueck nach /data/vault/Agenten-Logs/".

## Ressourcenverbrauch im Auge behalten
```powershell
.\scripts\monitor-resources.ps1
```
Zeigt VRAM/RAM/Ollama-Prozess laufend an. Bei knappem VRAM: kein 14B-Modell
gleichzeitig mit Docker-Workloads laufen lassen, ggf. auf 7B wechseln.
