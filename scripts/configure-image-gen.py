#!/usr/bin/env python
"""Verdrahtet die lokale sd-api (Automatic1111-kompatibel) in Open WebUI."""
import json
import sqlite3
import time

DB_PATH = "/app/backend/data/webui.db"
NOW = int(time.time())

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

settings = {
    "image_generation.enable": True,
    "image_generation.engine": "automatic1111",
    "image_generation.automatic1111.base_url": "http://sd-api:7860",
    "image_generation.automatic1111.api_auth": "",
    "image_generation.automatic1111.api_params": {},
    "image_generation.model": "sd-turbo",
    "image_generation.size": "512x512",
    "image_generation.steps": 2,
    "image_generation.prompt.enable": True,
}

for key, value in settings.items():
    cur.execute(
        "UPDATE config SET value=?, updated_at=? WHERE key=?",
        (json.dumps(value), NOW, key),
    )

con.commit()
print("Image-Generation-Config gesetzt:")
for k, v in settings.items():
    print(f"  {k} = {v}")
con.close()
