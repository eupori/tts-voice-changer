# Qwen3-TTS Toy Web (FastAPI)

Toy project to test **Qwen3-TTS VoiceDesign** from a simple web UI.

## What it does
- Input 1: **Voice prompt** (`instruct`) — describe the voice you want in natural language.
- Input 2: **Text** — what to speak.
- Output: A generated **.wav** you can play in the browser.

## Requirements
- Python **3.12** recommended
- macOS: you may need **sox** (qwen-tts depends on it)
  - `brew install sox`

## Setup (macOS)
```bash
git clone <YOUR_REPO_URL>
cd qwen3-tts-toy

python3 -m venv .venv
source .venv/bin/activate

pip install -U pip
pip install -r requirements.txt
```

## Run
```bash
uvicorn app.main:app --reload --port 8000
```
Open: http://127.0.0.1:8000

## Notes
- Default runtime device is **CPU** for maximum compatibility.
- If you want to try Apple Silicon acceleration, set:
  - `QWEN_TTS_DEVICE=mps`
  - Example: `QWEN_TTS_DEVICE=mps uvicorn app.main:app --reload`

## Model
Default model id:
- `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`

You can override via env:
- `QWEN_TTS_MODEL_ID=Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`

## Safety / license
- Qwen3-TTS repo license: Apache-2.0 (per upstream).
- Be careful with voice design / cloning and consent if you turn this into a product.
