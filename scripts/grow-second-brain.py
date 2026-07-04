#!/usr/bin/env python
"""Laesst das Cortex Second Brain automatisch waschsen.

Wird per Windows Scheduled Task periodisch ausgefuehrt:
1. Zieht alle Claude-Code-Sessions nach (Sicherheitsnetz zum SessionEnd-Hook).
2. Scannt Desktop-Projektordner nach README/Doku und verlinkt/aktualisiert sie in Vault/Projekte/.
3. Haengt einen Ressourcen-Schnappschuss (RAM/VRAM/GPU) an ein Langzeit-CSV-Log an.
4. Schreibt eine zusammenfassende Status-Notiz.
"""
import csv
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

VAULT_DIR = Path(r"C:\Local AI\Vault")
PROJEKTE_DIR = VAULT_DIR / "Projekte"
DESKTOP_DIR = Path(r"C:\Users\Paul\Desktop")
RESOURCE_LOG = Path(r"C:\Local AI\data\resource-history.csv")
STATUS_NOTE = VAULT_DIR / "Agenten-Logs" / "Second-Brain-Wachstum.md"
MANIFEST_PATH = PROJEKTE_DIR / ".growth-manifest.json"

SKIP_EXTENSIONS = {".lnk", ".url", ".ini", ".zip", ".txt"}


def load_manifest():
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {}


def save_manifest(m):
    PROJEKTE_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(m, indent=2), encoding="utf-8")


def run_session_export():
    script = Path(r"C:\Local AI\scripts\export-claude-sessions.py")
    result = subprocess.run([sys.executable, str(script), "--all"], capture_output=True, text=True)
    return result.stdout.strip()


def find_readme(project_dir: Path) -> Path | None:
    for pattern in ("README.md", "readme.md", "Readme.md"):
        candidate = project_dir / pattern
        if candidate.exists():
            return candidate
    for p in project_dir.rglob("README.md"):
        if len(p.relative_to(project_dir).parts) <= 3:
            return p
    return None


def sync_desktop_projects(manifest: dict) -> list[str]:
    updated = []
    PROJEKTE_DIR.mkdir(parents=True, exist_ok=True)
    if not DESKTOP_DIR.exists():
        return updated

    for entry in DESKTOP_DIR.iterdir():
        if not entry.is_dir():
            continue
        if entry.name.startswith("."):
            continue

        readme = find_readme(entry)
        out_path = PROJEKTE_DIR / f"{entry.name}.md"

        if readme:
            mtime = readme.stat().st_mtime
            key = f"readme::{entry.name}"
            if manifest.get(key) == mtime:
                continue
            content = readme.read_text(encoding="utf-8", errors="replace")
            note = (
                "---\n"
                f"quelle: \"{readme}\"\n"
                f"projekt: {entry.name}\n"
                f"synchronisiert: {datetime.now().isoformat()}\n"
                "---\n\n"
                f"# {entry.name}\n\n"
                f"> Automatisch gespiegelt aus `{readme}`\n\n"
                f"{content}\n"
            )
            out_path.write_text(note, encoding="utf-8")
            manifest[key] = mtime
            updated.append(entry.name)
        else:
            # Kein README: nur ein Verweis-Stub anlegen, falls noch nicht vorhanden
            if out_path.exists():
                continue
            files = [f.name for f in entry.iterdir() if f.is_file()][:15]
            note = (
                "---\n"
                f"quelle: \"{entry}\"\n"
                f"projekt: {entry.name}\n"
                f"synchronisiert: {datetime.now().isoformat()}\n"
                "---\n\n"
                f"# {entry.name}\n\n"
                f"> Kein README gefunden. Ordnerinhalt (Auszug):\n\n"
                + "\n".join(f"- {f}" for f in files)
                + "\n"
            )
            out_path.write_text(note, encoding="utf-8")
            manifest[f"stub::{entry.name}"] = time.time()
            updated.append(f"{entry.name} (Stub)")

    return updated


def log_resources():
    RESOURCE_LOG.parent.mkdir(parents=True, exist_ok=True)
    is_new = not RESOURCE_LOG.exists()

    def safe_run(cmd):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            return r.stdout.strip()
        except Exception:
            return ""

    gpu_out = safe_run([
        "nvidia-smi",
        "--query-gpu=memory.used,memory.total,utilization.gpu",
        "--format=csv,noheader,nounits",
    ])
    vram_used, vram_total, gpu_util = ("", "", "")
    if gpu_out:
        parts = [p.strip() for p in gpu_out.split(",")]
        if len(parts) == 3:
            vram_used, vram_total, gpu_util = parts

    with open(RESOURCE_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["timestamp", "vram_used_mb", "vram_total_mb", "gpu_util_pct"])
        writer.writerow([datetime.now().isoformat(), vram_used, vram_total, gpu_util])


def write_status_note(updated_projects, session_export_result):
    STATUS_NOTE.parent.mkdir(parents=True, exist_ok=True)
    all_notes = list(VAULT_DIR.rglob("*.md"))
    content = (
        "---\n"
        f"letzter_lauf: {datetime.now().isoformat()}\n"
        "---\n\n"
        "# Second Brain Wachstum\n\n"
        "Automatisch generiert vom Scheduled Task `Cortex-SecondBrain-Growth`.\n\n"
        f"**Notizen gesamt im Vault:** {len(all_notes)}\n\n"
        f"**Zuletzt aktualisierte Projekt-Notizen:**\n"
        + ("\n".join(f"- [[Projekte/{p}|{p}]]" for p in updated_projects) if updated_projects else "- (keine Aenderungen seit letztem Lauf)")
        + "\n\n**Session-Export-Log:**\n```\n"
        + (session_export_result or "keine neuen Sessions")
        + "\n```\n"
    )
    STATUS_NOTE.write_text(content, encoding="utf-8")


def main():
    manifest = load_manifest()
    session_result = run_session_export()
    updated = sync_desktop_projects(manifest)
    save_manifest(manifest)
    log_resources()
    write_status_note(updated, session_result)
    print(f"Second Brain Wachstum: {len(updated)} Projekt-Notizen aktualisiert.")
    for u in updated:
        print(f"  -> {u}")


if __name__ == "__main__":
    main()
