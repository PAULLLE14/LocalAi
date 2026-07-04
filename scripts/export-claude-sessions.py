#!/usr/bin/env python
"""Exportiert Claude Code Sessions (~/.claude/projects/**/*.jsonl) als Markdown-Notizen in den Obsidian-Vault.

Zwei Modi:
  --all           Durchsucht alle Projekte, exportiert alle Sessions (ueberspringt bereits exportierte).
  --hook          Liest ein einzelnes Hook-Event (JSON) von stdin und exportiert nur diese eine Session.
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

CLAUDE_PROJECTS_DIR = Path(os.environ.get("USERPROFILE", str(Path.home()))) / ".claude" / "projects"
VAULT_OUT_DIR = Path(r"C:\Local AI\Vault\Agenten-Logs\Claude-Code-Verlauf")
MANIFEST_PATH = VAULT_OUT_DIR / ".exported-manifest.json"


def load_manifest():
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {}


def save_manifest(manifest):
    VAULT_OUT_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def project_name_from_dir(dirname: str) -> str:
    # Fallback, falls kein cwd in der Session gefunden wurde.
    cleaned = dirname.replace("--", ":\\").replace("-", "\\")
    return cleaned.rstrip("\\").split("\\")[-1] or dirname


def project_name_from_cwd(cwd: str, fallback_dirname: str) -> str:
    if cwd:
        name = cwd.replace("/", "\\").rstrip("\\").split("\\")[-1]
        if name:
            return name
    return project_name_from_dir(fallback_dirname)


def extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if not isinstance(block, dict):
                continue
            btype = block.get("type")
            if btype == "text":
                parts.append(block.get("text", ""))
            elif btype == "tool_use":
                parts.append(f"\n> 🔧 Tool: `{block.get('name', '?')}`\n")
            elif btype == "tool_result":
                pass  # tool output raw, meist zu lang/nutzlos fuer Notiz
        return "\n".join(p for p in parts if p)
    return ""


def transcript_to_markdown(jsonl_path: Path) -> tuple[str, str, str]:
    """Returns (markdown_body, first_user_message, project_cwd)."""
    lines_out = []
    first_user_msg = ""
    cwd = ""
    session_date = ""

    with jsonl_path.open("r", encoding="utf-8", errors="replace") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                entry = json.loads(raw)
            except json.JSONDecodeError:
                continue

            etype = entry.get("type")
            if etype not in ("user", "assistant"):
                continue
            if entry.get("isSidechain"):
                continue

            msg = entry.get("message", {})
            role = msg.get("role", etype)
            text = extract_text(msg.get("content"))
            if not text.strip():
                continue

            if not cwd:
                cwd = entry.get("cwd", "")
            if not session_date and entry.get("timestamp"):
                session_date = entry["timestamp"]
            if role == "user" and not first_user_msg:
                first_user_msg = text.strip().splitlines()[0][:120]

            ts = entry.get("timestamp", "")
            label = "🧑 Du" if role == "user" else "🤖 Claude"
            lines_out.append(f"### {label} ({ts})\n\n{text.strip()}\n")

    return "\n".join(lines_out), first_user_msg, cwd


def export_session(jsonl_path: Path, project_dir_name: str, manifest: dict) -> Path | None:
    key = str(jsonl_path)
    mtime = jsonl_path.stat().st_mtime
    if manifest.get(key) == mtime:
        return None  # unveraendert seit letztem Export

    body, first_msg, cwd = transcript_to_markdown(jsonl_path)
    if not body.strip():
        manifest[key] = mtime
        return None

    project_name = project_name_from_cwd(cwd, project_dir_name)
    session_id = jsonl_path.stem
    out_dir = VAULT_OUT_DIR / project_name
    out_dir.mkdir(parents=True, exist_ok=True)

    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    invalid_chars = '<>:"/\\|?*'
    safe_title = "".join("-" if c in invalid_chars else c for c in (first_msg or "Session"))
    safe_title = safe_title.strip().rstrip(".")[:60]
    out_path = out_dir / f"{date_str}_{session_id[:8]}_{safe_title}.md".replace(" ", "_")

    frontmatter = (
        "---\n"
        f"session_id: {session_id}\n"
        f"project: {project_name}\n"
        f"cwd: \"{cwd}\"\n"
        f"exportiert: {datetime.now(timezone.utc).isoformat()}\n"
        "---\n\n"
    )
    title = f"# Claude Code Session: {first_msg or session_id}\n\n"

    out_path.write_text(frontmatter + title + body, encoding="utf-8")
    manifest[key] = mtime
    return out_path


def rebuild_index():
    entries = []
    for project_dir in sorted(VAULT_OUT_DIR.iterdir()):
        if not project_dir.is_dir():
            continue
        for note in sorted(project_dir.glob("*.md")):
            entries.append(f"- [[{project_dir.name}/{note.stem}|{note.stem}]]")
    index_path = VAULT_OUT_DIR / "Index.md"
    content = "# Claude Code Verlauf – Index\n\nAutomatisch generiert.\n\n" + "\n".join(entries) + "\n"
    index_path.write_text(content, encoding="utf-8")


def run_all():
    manifest = load_manifest()
    exported = []
    if not CLAUDE_PROJECTS_DIR.exists():
        print(f"Kein Projekte-Ordner gefunden: {CLAUDE_PROJECTS_DIR}")
        return
    for project_dir in CLAUDE_PROJECTS_DIR.iterdir():
        if not project_dir.is_dir():
            continue
        for jsonl_path in project_dir.glob("*.jsonl"):
            result = export_session(jsonl_path, project_dir.name, manifest)
            if result:
                exported.append(result)
    save_manifest(manifest)
    rebuild_index()
    print(f"Exportiert: {len(exported)} Session(s)")
    for p in exported:
        print(f"  -> {p}")


def run_hook():
    raw = sys.stdin.read()
    try:
        event = json.loads(raw)
    except json.JSONDecodeError:
        print("Hook-Input konnte nicht geparst werden.", file=sys.stderr)
        return
    transcript_path = event.get("transcript_path")
    if not transcript_path:
        return
    jsonl_path = Path(transcript_path)
    if not jsonl_path.exists():
        return
    project_dir_name = jsonl_path.parent.name
    manifest = load_manifest()
    result = export_session(jsonl_path, project_dir_name, manifest)
    save_manifest(manifest)
    if result:
        rebuild_index()
        print(f"Session exportiert nach: {result}")


if __name__ == "__main__":
    if "--hook" in sys.argv:
        run_hook()
    else:
        run_all()
