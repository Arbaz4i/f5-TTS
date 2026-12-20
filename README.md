# F5-TTS Web Studio

A local-first web interface for F5-TTS voice generation. The app provides an audio-reference upload, optional reference transcript, text input, generation status, audio preview, and WAV download.

**Use only your own voice or a voice you have explicit permission to use. Do not use generated audio to impersonate or deceive people.**

## 1. Requirements

- Python 3.10 or 3.11
- F5-TTS installed in a Python environment
- A compatible PyTorch setup (CPU/GPU support depends on your F5-TTS installation)
- FFmpeg may be required by your F5-TTS audio stack

This ZIP contains the web interface and API wrapper, not the F5-TTS model weights. Model files are large and are managed by the F5-TTS installation.

## 2. Install F5-TTS

Follow the official installation instructions for your operating system and hardware:

- https://github.com/SWivid/F5-TTS

Make sure `f5-tts_infer-cli` works in the same terminal/environment where you will start this web app. The official CLI inference pattern is:

```bash
f5-tts_infer-cli --model F5TTS_v1_Base \
  --ref_audio "reference.wav" \
  --ref_text "Words spoken in the reference audio." \
  --gen_text "Text to generate."
```

If the command is not on PATH, set `F5_TTS_COMMAND` to its full executable path.

## 3. Start the web app

### Windows

1. Open the terminal in this folder.
2. Activate the Python environment where F5-TTS is installed.
3. Run `run_windows.bat`, or run the commands below:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

If F5-TTS is installed in a separate environment, activate that environment before starting the app and install this project's requirements there.

### Linux / macOS

```bash
chmod +x run_linux_mac.sh
./run_linux_mac.sh
```

Open **http://127.0.0.1:8000** in your browser.

## 4. Test the interface without model setup

For a UI-only test, activate your app environment and run:

**Windows PowerShell**
```powershell
$env:DEMO_MODE="true"
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

**Linux / macOS**
```bash
DEMO_MODE=true python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Demo mode returns a one-second silent WAV so you can test upload, validation, player, and download. It does not generate speech. Turn demo mode off for real F5-TTS inference.

## 5. Configuration

| Variable | Default | Purpose |
|---|---|---|
| `F5_TTS_COMMAND` | `f5-tts_infer-cli` | CLI executable or full path |
| `F5_TTS_MODEL` | `F5TTS_v1_Base` | F5-TTS model name |
| `DEMO_MODE` | `false` | UI test mode; silent WAV only |

The app binds to `127.0.0.1` by default, so it is not exposed to your local network. Do not expose it publicly without adding authentication, rate limits, HTTPS, and appropriate privacy controls.

## 6. Notes

- Reference audio upload limit: 20 MB.
- Supported file extensions: WAV, MP3, FLAC, M4A, OGG.
- Generated WAV files are stored in `outputs/`.
- The app uses the official F5-TTS CLI documented in the upstream README.
- For best results, use a clean, short reference recording and enter an accurate transcript when available.

## License

This wrapper is provided as a starter project. F5-TTS is a separate upstream project; review its license and model terms before use or redistribution.
