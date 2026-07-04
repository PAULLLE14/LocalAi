"""Cortex Dashboard Backend.

Sammelt Live-Daten (GPU/RAM/Ollama/Docker/Vault) und stellt sie als JSON-API
sowie die statische Frontend-Seite bereit. Laeuft nativ auf dem Windows-Host
(nicht im Container), damit direkter Zugriff auf nvidia-smi/docker/Dateisystem
moeglich ist.
"""
import json
import subprocess
import threading
import time
from collections import deque
from pathlib import Path

import psutil
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).parent
VAULT_DIR = Path(r"C:\Local AI\Vault")
DOCKER_EXE = r"C:\Program Files\Docker\Docker\resources\bin\docker.exe"

HISTORY_LEN = 60  # ~5 Minuten bei 5s-Intervall
history = {
    "t": deque(maxlen=HISTORY_LEN),
    "vram_used": deque(maxlen=HISTORY_LEN),
    "vram_total": deque(maxlen=HISTORY_LEN),
    "ram_used": deque(maxlen=HISTORY_LEN),
    "ram_total": deque(maxlen=HISTORY_LEN),
    "gpu_util": deque(maxlen=HISTORY_LEN),
}

latest = {}
lock = threading.Lock()


def safe_run(cmd, timeout=4):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception:
        return ""


def get_gpu():
    out = safe_run([
        "nvidia-smi",
        "--query-gpu=name,memory.used,memory.total,utilization.gpu,temperature.gpu",
        "--format=csv,noheader,nounits",
    ])
    if not out:
        return None
    parts = [p.strip() for p in out.split(",")]
    if len(parts) < 5:
        return None
    return {
        "name": parts[0],
        "vram_used_mb": float(parts[1]),
        "vram_total_mb": float(parts[2]),
        "util_pct": float(parts[3]),
        "temp_c": float(parts[4]),
    }


def get_ram():
    vm = psutil.virtual_memory()
    return {
        "used_gb": round((vm.total - vm.available) / (1024 ** 3), 2),
        "total_gb": round(vm.total / (1024 ** 3), 2),
        "pct": vm.percent,
    }


def get_ollama():
    try:
        tags = requests.get("http://localhost:11434/api/tags", timeout=2).json()
        ps = requests.get("http://localhost:11434/api/ps", timeout=2).json()
        return {
            "installed": [m["name"] for m in tags.get("models", [])],
            "loaded": [m["name"] for m in ps.get("models", [])],
            "online": True,
        }
    except Exception:
        return {"installed": [], "loaded": [], "online": False}


def get_docker():
    out = safe_run([DOCKER_EXE, "ps", "--format", "{{.Names}}|{{.Status}}"])
    containers = []
    for line in out.splitlines():
        if "|" not in line:
            continue
        name, status = line.split("|", 1)
        containers.append({
            "name": name,
            "status": status,
            "healthy": "healthy" in status.lower() or "up" in status.lower(),
        })
    return containers


def get_obsidian():
    try:
        requests.get("https://127.0.0.1:27123/", timeout=1.5, verify=False)
        return True
    except Exception:
        return False


def get_sd_api():
    try:
        r = requests.get("http://localhost:7860/health", timeout=2)
        return r.json()
    except Exception:
        return {"status": "offline"}


def get_vault_stats():
    stats = {
        "claude_ai_notes": 0,
        "claude_code_notes": 0,
        "total_notes": 0,
        "last_export": None,
        "claude_code_last": None,
    }
    try:
        ai_dir = VAULT_DIR / "Agenten-Logs" / "Claude-ai-Verlauf"
        code_dir = VAULT_DIR / "Agenten-Logs" / "Claude-Code-Verlauf"
        ai_notes = list(ai_dir.glob("*.md")) if ai_dir.exists() else []
        code_notes = list(code_dir.rglob("*.md")) if code_dir.exists() else []
        all_md = list(VAULT_DIR.rglob("*.md"))
        stats["claude_ai_notes"] = len(ai_notes)
        stats["claude_code_notes"] = len(code_notes)
        stats["total_notes"] = len(all_md)
        if all_md:
            newest = max(all_md, key=lambda p: p.stat().st_mtime)
            stats["last_export"] = time.strftime(
                "%Y-%m-%d %H:%M", time.localtime(newest.stat().st_mtime)
            )
        if code_notes:
            newest_code = max(code_notes, key=lambda p: p.stat().st_mtime)
            stats["claude_code_last"] = time.strftime(
                "%Y-%m-%d %H:%M", time.localtime(newest_code.stat().st_mtime)
            )
    except Exception:
        pass
    return stats


def poll_loop():
    while True:
        gpu = get_gpu()
        ram = get_ram()
        now = time.strftime("%H:%M:%S")

        with lock:
            history["t"].append(now)
            history["vram_used"].append(gpu["vram_used_mb"] if gpu else 0)
            history["vram_total"].append(gpu["vram_total_mb"] if gpu else 0)
            history["ram_used"].append(ram["used_gb"])
            history["ram_total"].append(ram["total_gb"])
            history["gpu_util"].append(gpu["util_pct"] if gpu else 0)

            latest["gpu"] = gpu
            latest["ram"] = ram
            latest["ollama"] = get_ollama()
            latest["docker"] = get_docker()
            latest["sd_api"] = get_sd_api()
            latest["obsidian_open"] = get_obsidian()
            latest["vault"] = get_vault_stats()
            latest["updated_at"] = now

        time.sleep(5)


app = FastAPI(title="Cortex Dashboard")


@app.middleware("http")
async def no_cache(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response


@app.get("/api/stats")
def api_stats():
    with lock:
        return JSONResponse({
            "latest": latest,
            "history": {k: list(v) for k, v in history.items()},
        })


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "static" / "index.html")


app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


threading.Thread(target=poll_loop, daemon=True).start()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8090)
