#!/usr/bin/env python
"""Importiert einen Claude.ai Datenexport (ZIP mit conversations.json) als Markdown-Notizen in den Obsidian-Vault.

Usage:
  python export-claude-ai-history.py "<pfad-zur-zip-datei>"
"""
import json
import sys
import zipfile
from datetime import datetime
from pathlib import Path

VAULT_OUT_DIR = Path(r"C:\Local AI\Vault\Agenten-Logs\Claude-ai-Verlauf")
INVALID_CHARS = '<>:"/\\|?*'


def sanitize(name: str, maxlen: int = 60) -> str:
    cleaned = "".join("-" if c in INVALID_CHARS else c for c in name)
    return cleaned.strip().rstrip(".")[:maxlen] or "Unbenannt"


def extract_text(content) -> str:
    if not isinstance(content, list):
        return ""
    parts = []
    for block in content:
        if not isinstance(block, dict):
            continue
        btype = block.get("type")
        if btype == "text":
            parts.append(block.get("text", ""))
        elif btype == "tool_use":
            parts.append(f"\n> 🔧 Tool: `{block.get('name', '?')}`\n")
        # thinking / tool_result / token_budget bewusst ausgelassen (zu lang/intern)
    return "\n".join(p for p in parts if p)


def conversation_to_markdown(conv: dict) -> str:
    lines = []
    name = conv.get("name") or "Unbenannte Konversation"
    summary = conv.get("summary", "")
    lines.append(f"# {name}\n")
    if summary:
        lines.append(f"> **Zusammenfassung:** {summary}\n")

    for msg in conv.get("chat_messages", []):
        sender = msg.get("sender")
        text = extract_text(msg.get("content")) or msg.get("text", "")
        if not text.strip():
            continue
        label = "🧑 Du" if sender == "human" else "🤖 Claude"
        ts = msg.get("created_at", "")
        lines.append(f"### {label} ({ts})\n\n{text.strip()}\n")

    return "\n".join(lines)


def run(zip_path: str):
    zpath = Path(zip_path)
    if not zpath.exists():
        print(f"Datei nicht gefunden: {zpath}")
        return

    VAULT_OUT_DIR.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        if "conversations.json" not in names:
            print("Keine conversations.json in der ZIP gefunden.")
            return
        conversations = json.loads(z.read("conversations.json"))

    index_entries = []
    written = 0
    for conv in conversations:
        name = conv.get("name") or "Unbenannt"
        created = conv.get("created_at", "")[:10] or "unbekannt-datum"
        uuid = conv.get("uuid", "")[:8]
        safe_name = sanitize(name)
        filename = f"{created}_{uuid}_{safe_name}.md".replace(" ", "_")
        out_path = VAULT_OUT_DIR / filename

        body = conversation_to_markdown(conv)
        if not body.strip():
            continue

        frontmatter = (
            "---\n"
            f"quelle: claude.ai\n"
            f"uuid: {conv.get('uuid', '')}\n"
            f"erstellt: {conv.get('created_at', '')}\n"
            f"aktualisiert: {conv.get('updated_at', '')}\n"
            "---\n\n"
        )
        out_path.write_text(frontmatter + body, encoding="utf-8")
        written += 1
        index_entries.append((created, f"- {created} — [[{out_path.stem}|{name}]]"))

    index_entries.sort(key=lambda x: x[0], reverse=True)
    index_path = VAULT_OUT_DIR / "Index.md"
    content = (
        "# Claude.ai Verlauf – Index\n\n"
        f"Importiert am {datetime.now().strftime('%Y-%m-%d')} aus Datenexport. "
        f"{written} Konversationen.\n\n"
        + "\n".join(e[1] for e in index_entries)
        + "\n"
    )
    index_path.write_text(content, encoding="utf-8")

    print(f"Importiert: {written} Konversationen -> {VAULT_OUT_DIR}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Nutzung: python export-claude-ai-history.py <pfad-zur-zip>")
        sys.exit(1)
    run(sys.argv[1])
