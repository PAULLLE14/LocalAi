#!/usr/bin/env python
"""Konfiguriert Open WebUI direkt ueber die SQLite-DB im laufenden Container.
Behebt: Function-Calling-Halluzination, setzt Task-Modell, Default-Modelle, Cortex-Persona.
Wird via `docker exec open-webui python3 - < configure-open-webui.py` ausgefuehrt.
"""
import json
import sqlite3
import time

DB_PATH = "/app/backend/data/webui.db"
NOW = int(time.time())

CORTEX_SYSTEM_PROMPT = (
    "Du bist Cortex, Pauls persoenlicher lokaler KI-Assistent. Du laeufst komplett "
    "offline auf seiner eigenen Hardware. Antworte direkt, klar und ohne unnoetige "
    "Floskeln. Nutze keine Tools oder Funktionsaufrufe, es sei denn, sie werden dir "
    "explizit zur Verfuegung gestellt - erfinde niemals JSON-Funktionsaufrufe. "
    "Bei Coding-Fragen antworte praezise mit Codebeispielen. Du bist Teil eines "
    "Hybrid-Setups zusammen mit Claude Code/Desktop und GitHub Copilot; du bist die "
    "schnelle, private, lokale Instanz fuer alltaegliche Aufgaben."
)

MODELS = [
    {
        "id": "qwen2.5-coder:14b",
        "name": "Cortex (Qwen 14B - Qualitaet)",
        "description": "Bestes lokales Modell fuer Coding & komplexe Fragen",
    },
    {
        "id": "qwen2.5-coder:7b",
        "name": "Cortex (Qwen 7B - Schnell)",
        "description": "Schnelles Modell fuer Alltagsfragen",
    },
    {
        "id": "deepseek-r1:8b",
        "name": "Cortex (DeepSeek R1 - Reasoning)",
        "description": "Reasoning-Modell fuer Planung & Analyse",
    },
]

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

# 1) Task-Modell (Titel/Tags/Autocomplete) auf schnelles Modell setzen statt leer/embed
cur.execute(
    "UPDATE config SET value=?, updated_at=? WHERE key=?",
    (json.dumps("qwen2.5-coder:7b"), NOW, "task.model.default"),
)

# 2) Default-Chat-Modelle setzen (14b zuerst, keine Embedding-Modelle im Chat-Dropdown)
cur.execute(
    "UPDATE config SET value=?, updated_at=? WHERE key=?",
    (json.dumps("qwen2.5-coder:14b,qwen2.5-coder:7b,deepseek-r1:8b"), NOW, "ui.default_models"),
)

# 3) Fuer jedes Modell einen expliziten Eintrag mit function_calling=default (nicht native)
#    und System-Prompt anlegen/ueberschreiben.
for m in MODELS:
    params = {
        "system": CORTEX_SYSTEM_PROMPT,
        "function_calling": "default",
    }
    meta = {
        "profile_image_url": "/static/favicon.png",
        "description": m["description"],
        "suggestion_prompts": None,
        "tags": [{"name": "cortex"}],
        "capabilities": {"vision": False, "citations": True},
    }
    cur.execute(
        "SELECT id FROM model WHERE id=?", (m["id"],)
    )
    exists = cur.fetchone()
    if exists:
        cur.execute(
            "UPDATE model SET name=?, params=?, meta=?, updated_at=?, is_active=1 WHERE id=?",
            (m["name"], json.dumps(params), json.dumps(meta), NOW, m["id"]),
        )
    else:
        cur.execute(
            "INSERT INTO model (id, user_id, base_model_id, name, params, meta, updated_at, created_at, is_active) "
            "VALUES (?, ?, NULL, ?, ?, ?, ?, ?, 1)",
            (m["id"], "a80a93b6-5a19-4d84-9b41-c049feaa304c", m["name"], json.dumps(params), json.dumps(meta), NOW, NOW),
        )

con.commit()
print("Open WebUI Konfiguration aktualisiert:")
print("- task.model.default -> qwen2.5-coder:7b")
print("- ui.default_models -> qwen2.5-coder:14b,7b,deepseek-r1:8b")
for m in MODELS:
    print(f"- {m['id']}: function_calling=default, Cortex-System-Prompt gesetzt")
con.close()
