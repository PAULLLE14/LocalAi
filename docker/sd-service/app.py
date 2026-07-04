"""Minimaler Automatic1111-kompatibler Bildgenerierungs-Server auf Basis von SD-Turbo.
Implementiert nur die Endpunkte, die Open WebUI fuer seine 'automatic1111'-Integration braucht.
"""
import base64
import io
import os
import time

import torch
from diffusers import AutoPipelineForText2Image
from fastapi import FastAPI
from pydantic import BaseModel

MODEL_ID = "stabilityai/sd-turbo"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
DTYPE = torch.float16 if DEVICE == "cuda" else torch.float32

app = FastAPI(title="Cortex Image Service (SD-Turbo, A1111-kompatibel)")

pipe = None


def load_pipeline():
    global pipe
    if pipe is None:
        print(f"Lade {MODEL_ID} auf {DEVICE} ...", flush=True)
        pipe = AutoPipelineForText2Image.from_pretrained(
            MODEL_ID, torch_dtype=DTYPE, variant="fp16" if DEVICE == "cuda" else None
        )
        pipe = pipe.to(DEVICE)
        print("Modell geladen.", flush=True)
    return pipe


class Txt2ImgRequest(BaseModel):
    prompt: str = ""
    negative_prompt: str = ""
    steps: int = 2
    width: int = 512
    height: int = 512
    cfg_scale: float = 0.0
    seed: int = -1
    n_iter: int = 1
    batch_size: int = 1


@app.on_event("startup")
async def startup():
    load_pipeline()


@app.get("/sdapi/v1/sd-models")
async def sd_models():
    return [{"title": "sd-turbo", "model_name": "sd-turbo", "hash": "sdturbo", "filename": "sd-turbo"}]


@app.get("/sdapi/v1/options")
async def get_options():
    return {"sd_model_checkpoint": "sd-turbo"}


@app.post("/sdapi/v1/options")
async def set_options():
    return {}


@app.get("/sdapi/v1/samplers")
async def samplers():
    return [{"name": "Default", "aliases": [], "options": {}}]


@app.post("/sdapi/v1/txt2img")
async def txt2img(req: Txt2ImgRequest):
    p = load_pipeline()
    generator = None
    if req.seed and req.seed >= 0:
        generator = torch.Generator(device=DEVICE).manual_seed(req.seed)

    # SD-Turbo ist auf 1-4 Steps und guidance_scale=0 optimiert (Distillation).
    steps = max(1, min(req.steps or 2, 4))
    width = req.width or 512
    height = req.height or 512

    images_b64 = []
    n = max(1, req.n_iter * req.batch_size)
    for _ in range(n):
        result = p(
            prompt=req.prompt,
            num_inference_steps=steps,
            guidance_scale=0.0,
            width=width,
            height=height,
            generator=generator,
        )
        img = result.images[0]
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        images_b64.append(base64.b64encode(buf.getvalue()).decode("utf-8"))

    return {
        "images": images_b64,
        "parameters": req.dict(),
        "info": "{}",
    }


@app.get("/health")
async def health():
    return {"status": "ok", "device": DEVICE, "model_loaded": pipe is not None}
