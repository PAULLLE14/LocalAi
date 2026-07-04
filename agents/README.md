# Agent-Workflows

## Zielbild
- Lokale Modelle liefern Privacy und Kostenkontrolle.
- Copilot bleibt fuer IDE-nahe Produktivitaet aktiv.
- Claude wird fuer Strategie/Long-Context eingesetzt.
- MCP verbindet alles mit Tools (Filesystem, GitHub, etc.).

## Praktischer Workflow
1. Coding in VS Code mit Copilot + Continue (Ollama)
2. Agent-Aufgaben ueber MCP-Server ausfuehren
3. Ergebnisse in Obsidian dokumentieren
4. Groessere Architekturfragen in Claude ausarbeiten

## Startreihenfolge
1. `./scripts/start-ollama.ps1`
2. `./scripts/start-mcp-filesystem.ps1`
3. optional `./scripts/start-mcp-github.ps1`

## Agent-Ideen
- PR-Review-Agent: liest Diff, erstellt Risikoanalyse
- Refactor-Agent: plant und fuehrt modulweise Umbau aus
- Research-Agent: sammelt Loesungsoptionen und vergleicht
