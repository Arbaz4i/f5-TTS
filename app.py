from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import uuid
import wave
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
ALLOWED_EXTENSIONS = {".wav", ".mp3", ".flac", ".m4a", ".ogg"}
F5_COMMAND = os.getenv("F5_TTS_COMMAND", "f5-tts_infer-cli")
F5_MODEL = os.getenv("F5_TTS_MODEL", "F5TTS_v1_Base")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

app = FastAPI(title="F5-TTS Web Studio", version="1.0.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
async def home():
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/status")
async def status():
    available = shutil.which(F5_COMMAND) is not None
    return {
        "ready": DEMO_MODE or available,
        "demo_mode": DEMO_MODE,
        "engine_found": available,
        "model": F5_MODEL,
        "message": (
            "Demo mode is enabled. Generated audio is a short silent test file."
            if DEMO_MODE else
            ("F5-TTS CLI detected." if available else
             "F5-TTS CLI not found. Install F5-TTS in this Python environment.")
        ),
    }


@app.post("/api/generate")
async def generate(
    reference_audio: UploadFile = File(...),
    reference_text: str = Form(""),
    generated_text: str = Form(...),
    consent: bool = Form(False),
):
    if not consent:
        raise HTTPException(400, "Please confirm that you own this voice or have permission to use it.")
    if not generated_text.strip():
        raise HTTPException(400, "Enter the text you want to generate.")
    if len(generated_text) > 5000:
        raise HTTPException(400, "Text is too long. Limit: 5,000 characters.")
    if len(reference_text) > 2000:
        raise HTTPException(400, "Reference transcript is too long.")
    suffix = Path(reference_audio.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Upload WAV, MP3, FLAC, M4A, or OGG audio.")

    payload = await reference_audio.read()
    if not payload:
        raise HTTPException(400, "The uploaded audio file is empty.")
    if len(payload) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Audio file is larger than 20 MB.")

    job_id = uuid.uuid4().hex
    output_name = f"{job_id}.wav"
    final_output = OUTPUT_DIR / output_name

    with tempfile.TemporaryDirectory(prefix="f5tts-") as temp:
        temp_dir = Path(temp)
        ref_path = temp_dir / f"reference{suffix}"
        out_dir = temp_dir / "generated"
        out_dir.mkdir()
        ref_path.write_bytes(payload)

        if DEMO_MODE:
            # A valid, clearly-labelled silent WAV for testing the UI only.
            with wave.open(str(final_output), "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(22050)
                wav.writeframes(b"\x00\x00" * 22050)
            return {"audio_url": f"/outputs/{output_name}", "demo_mode": True}

        if shutil.which(F5_COMMAND) is None:
            raise HTTPException(
                503,
                "F5-TTS CLI was not found. Activate the environment where F5-TTS is installed, "
                "or set F5_TTS_COMMAND to the CLI executable path."
            )

        command = [
            F5_COMMAND,
            "--model", F5_MODEL,
            "--ref_audio", str(ref_path),
            "--ref_text", reference_text.strip(),
            "--gen_text", generated_text.strip(),
            "--output_dir", str(out_dir),
        ]
        try:
            result = subprocess.run(
                command,
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                timeout=900,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise HTTPException(504, "Generation timed out after 15 minutes.")
        except OSError as exc:
            raise HTTPException(500, f"Could not start F5-TTS: {exc}")

        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "Unknown F5-TTS error")[-3500:]
            raise HTTPException(500, f"F5-TTS generation failed:\n{detail}")

        candidates = sorted(out_dir.rglob("*.wav"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not candidates:
            detail = (result.stdout or "No WAV output was produced.")[-1500:]
            raise HTTPException(500, f"F5-TTS finished but no WAV file was found. {detail}")
        shutil.copy2(candidates[0], final_output)

    return {"audio_url": f"/outputs/{output_name}", "demo_mode": False}


@app.get("/outputs/{filename}")
async def get_output(filename: str):
    # Only serve generated WAV files from the outputs directory.
    if Path(filename).name != filename or not filename.endswith(".wav"):
        raise HTTPException(404, "Not found")
    path = OUTPUT_DIR / filename
    if not path.is_file():
        raise HTTPException(404, "Not found")
    return FileResponse(path, media_type="audio/wav", filename=filename)
