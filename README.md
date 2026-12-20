
# F5-TTS Web Studio

A modern, local-first web interface for [F5-TTS](https://github.com/SWivid/F5-TTS), designed to make AI-powered speech generation easier through a clean and responsive interface.

Upload a voice reference, enter your script, generate speech, listen to the result, and download your audio.

## Features

- Modern dark-themed web interface
- Upload voice reference audio
- Supported formats: WAV, MP3, FLAC, M4A and OGG
- Optional reference transcript
- Text-to-speech generation using F5-TTS
- Audio preview with built-in player
- Download generated WAV files
- Responsive desktop and mobile layout
- Local-first processing
- Demo mode for interface testing

## Tech Stack

- Python
- FastAPI
- HTML5
- CSS3
- JavaScript
- F5-TTS

## Requirements

- Python 3.10 or 3.11
- F5-TTS installed separately
- Compatible PyTorch environment
- FFmpeg if required by your F5-TTS installation

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Arbaz4i/f5tts-web-studio.git
cd f5tts-web-studio
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install F5-TTS

Follow the official installation instructions:

https://github.com/SWivid/F5-TTS

Make sure the `f5-tts_infer-cli` command is available in your active Python environment.

### 5. Run the application

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

### 6. Open in your browser

```text
http://127.0.0.1:8000
```

## Demo Mode

To test the interface without installing the F5-TTS model:

Windows PowerShell:

```powershell
$env:DEMO_MODE="true"
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Linux/macOS:

```bash
DEMO_MODE=true python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Demo mode generates a silent test WAV file. It does not generate actual speech.

## Project Structure

```text
f5tts-web-studio/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── run_windows.bat
├── run_linux_mac.sh
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
└── outputs/
```

## Responsible Use

Only upload your own voice or audio you have explicit permission to use.

Do not use generated speech to impersonate, deceive, or mislead others.

Avoid uploading private recordings without permission.

## Credits

**Publisher:** Arbaz4i

**Developer / Author:** Arbaz

**Project:** F5-TTS Web Studio

**Base Technology:** F5-TTS

**Official F5-TTS Repository:**
https://github.com/SWivid/F5-TTS

## License

This project is a web interface and integration wrapper for F5-TTS.

Review the upstream F5-TTS license and model terms before using or redistributing the underlying technology.

---

Made with care by **Arbaz4i**.
