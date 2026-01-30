import os
import uuid
from pathlib import Path

import torch
import soundfile as sf
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from qwen_tts import Qwen3TTSModel

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parent
OUTPUT_DIR = ROOT_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_ID = os.environ.get("QWEN_TTS_MODEL_ID", "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign")
DEVICE = os.environ.get("QWEN_TTS_DEVICE", "cpu")  # cpu | mps (maybe) | cuda:0
DTYPE = os.environ.get("QWEN_TTS_DTYPE", "float32")


def _parse_dtype(name: str):
    name = (name or "").lower()
    if name in {"bf16", "bfloat16"}:
        return torch.bfloat16
    if name in {"fp16", "float16", "half"}:
        return torch.float16
    return torch.float32


app = FastAPI(title="Qwen3-TTS Toy")

# static + templates
app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")
templates = Jinja2Templates(directory=str(ROOT_DIR / "templates"))


# Lazy-loaded singleton model (so import time stays fast)
_model: Qwen3TTSModel | None = None


def get_model() -> Qwen3TTSModel:
    global _model
    if _model is None:
        dtype = _parse_dtype(DTYPE)
        # NOTE: On macOS, FlashAttention2 isn't typically available.
        # Keep it simple for MVP.
        _model = Qwen3TTSModel.from_pretrained(
            MODEL_ID,
            device_map=DEVICE,
            dtype=dtype,
        )
    return _model


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "model_id": MODEL_ID,
            "device": DEVICE,
            "dtype": DTYPE,
        },
    )


@app.post("/generate")
def generate(
    voice_prompt: str = Form(..., description="Natural-language voice description (instruct)."),
    text: str = Form(..., description="Text to speak."),
    language: str = Form("Korean"),
):
    model = get_model()

    # Run voice design
    wavs, sr = model.generate_voice_design(
        text=text,
        language=language,
        instruct=voice_prompt,
    )

    file_id = str(uuid.uuid4())
    out_path = OUTPUT_DIR / f"{file_id}.wav"
    sf.write(str(out_path), wavs[0], sr)

    return RedirectResponse(url=f"/result/{file_id}", status_code=303)


@app.get("/result/{file_id}", response_class=HTMLResponse)
def result(request: Request, file_id: str):
    audio_url = f"/outputs/{file_id}.wav"
    return templates.TemplateResponse(
        "result.html",
        {
            "request": request,
            "audio_url": audio_url,
            "file_id": file_id,
        },
    )
