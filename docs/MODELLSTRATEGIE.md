# Modellstrategie fuer deinen PC

## Ziel
Smarte lokale Coding-AI mit guter Qualitaet, stabiler Latenz und genug Reserven fuer Agent-Workflows.

## Empfohlene Modelle (Ollama)
1. Primaer (Coding-Qualitaet): `qwen2.5-coder:14b`
2. Schnell (allt. Tasks): `qwen2.5-coder:7b`
3. Reasoning/Planung: `deepseek-r1:8b`

## Warum genau diese Auswahl
- `qwen2.5-coder:14b` ist auf 12 GB VRAM in quantisierter Form meist der beste Sweet Spot fuer Codequalitaet.
- `qwen2.5-coder:7b` reduziert Antwortzeit deutlich bei Routineaufgaben.
- `deepseek-r1:8b` hilft bei komplexeren Denk- und Planungsaufgaben.

## Was ich bewusst nicht als Standard empfehle
- 30B+ lokale Modelle: fuer dein Setup im Coding-Alltag meist zu langsam.
- Exotische Fine-Tunes ohne breite Community-Nutzung: oft instabil im Tooling.
