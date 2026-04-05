# Saarthi 2.0 - Realtime AI Interview Platform

This repository contains the audio service modules for a real-time AI interview platform, providing highly modular Speech-to-Text (STT) and Text-to-Speech (TTS) integrations for processing audio streams.

## Features

- **Local Whisper STT**: Uses the `openai-whisper` library locally for fast, private, and unmetered Speech-to-Text inference, specifically optimized with macOS SSL patches and thread-safe AsyncIO offloading.
- **Deepgram STT (Optional)**: Drop-in replacement available for high-performance cloud processing.
- **ElevenLabs TTS**: High-quality voice generation via ElevenLabs API streaming.
- **Async Component Design**: Non-blocking audio processing streams using `asyncio` and WebSockets.

---

## 🚀 Setup Instructions

### 1. System Dependencies
This project relies on OpenAI's Whisper model locally, which requires FFmpeg to process and decode audio chunks.

If you are on macOS, you can install FFmpeg using Homebrew:
```bash
brew install ffmpeg
```
*(On Ubuntu/Debian: `sudo apt update && sudo apt install ffmpeg`)*

### 2. Python Environment
Ensure you have Python 3.10+ installed. Create and activate a Virtual Environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

Install the required Python packages:
```bash
pip install -r requirements-audio.txt
```
*(This includes libraries such as `openai-whisper`, `soundfile`, `elevenlabs`, etc.)*

### 3. Environment Variables
Create a `.env` file in the root directory (alongside `config.py`) to store your API keys and configuration parameters:

```ini
# --- Required for ElevenLabs TTS ---
ELEVENLABS_API_KEY="your-elevenlabs-api-key"

# --- Whisper Local Configuration ---
# Models: "tiny", "base", "small", "medium", "large"
# "base" provides a great balance of speed and accuracy for real-time local tests
WHISPER_MODEL_SIZE="base"

# --- Optional Cloud Services ---
DEEPGRAM_API_KEY="your-deepgram-api-key"
OPENAI_API_KEY="your-openai-api-key"
```

---

## 🏃 Running the Application

You can easily test the underlying pipelines independently before integrating them into a larger FastAPI service by running the test harness. 

The test harness runs a functional check verifying that the Whisper models load properly, dummy audio is transcribed, and the ElevenLabs integration yields bytes seamlessly.

```bash
# Make sure your virtual environment is active!
python test_harness.py
```

### Note on First Run
> **Important:** The very first time `python test_harness.py` executes, Whisper will download the actual neural network weights (e.g. `base.pt`) to your local machine cache (usually `~/.cache/whisper`). This means your first execution may hang for several seconds or a minute depending on your internet connection. 
> Subsequent runs will detect the downloaded file locally and boot up almost instantly!
