# Chuks · One last fix

Chuks was a co-host for John's coding streams. The idea was to give chat a voice and let
viewers see the pause between a question and a punchline. John uses GPT Live now.
This is Chuks' last rehearsal.

**Play it offline:** download and extract the repository, then double-click
[`overlay/index.html`](overlay/index.html) in your file manager. Keep the overlay folder
together. Select **Play scene**. Use **Stop scene** or **Esc** to cut, then **Replay scene**
for another take. Close the tab to finish.

It's a silent, scripted 16-second scene. The F9 cue and chat message are simulated;
the animated OBS avatar is the original. No server, installation, microphone, account,
or API key. Open the file from disk (`file:`), not through a web server or GitHub's file viewer.

[See the illustrated walkthrough, evidence and limits](docs/features/OfflineRehearsal.md)

![Simulated chat and Chuks delivering the punchline in the offline rehearsal](docs/features/images/chuks-talking.png)

<details>
<summary>Original live system · historical reference, not needed for the rehearsal</summary>

The live prototype connected Whisper, Groq, Kokoro and OBS. The notes below describe
the original setup, not a supported service. **Starting FastAPI starts microphone capture**
and may contact external services. The live stack was not run for this exhibit.

### ✨ Features

- 🎤 **Real-time Speech-to-Text** — Groq Whisper with model rotation to dodge rate limits
- 🧠 **Streaming LLM** — Sentence-by-sentence responses (starts speaking while still thinking)
- 🔊 **Natural TTS** — 65+ voices via Kokoro (local Docker, zero API cost)
- 🎭 **OBS Avatar** — Animated SVG that syncs idle → thinking → talking states
- 🔇 **Wake Word** — Only responds when addressed ("Hey Chuks", "Yo Chuks")
- 🔁 **Echo Suppression** — Mic mutes during playback to prevent self-loops
- 📝 **Conversation Memory** — Remembers the last 30 messages per session
- ⚡ **Connection Pooling** — Singleton HTTP clients for minimal latency

---

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Your Mic   │────▶│  Whisper STT │────▶│ Wake Word    │
│ (sounddevice)│     │  (Groq API)  │     │   Filter     │
└──────────────┘     └──────────────┘     └──────┬───────┘
                                                  │
                                                  ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  OBS Overlay │◀────│  Orchestrator│◀────│  Trigger     │
│  (WebSocket) │     │  (Queue +    │     │  Queue       │
└──────────────┘     │   Cooldown)  │     └──────────────┘
                     └──────┬───────┘
                            │
                   ┌────────┼────────┐
                   ▼                 ▼
            ┌──────────┐     ┌──────────────┐
            │ Groq LLM │     │  Kokoro TTS  │
            │(streaming)│────▶│  (sentence   │──▶ 🔊 Speakers
            └──────────┘     │   by sentence)│
                             └──────────────┘
```

---

## Original live setup

### Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.11+ | Runtime |
| Docker | Any | Kokoro TTS server |
| OBS Studio | 28+ | Stream overlay |
| Groq API Key | — | [Get one free](https://console.groq.com) |

### 1. Clone & Install

```bash
git clone https://github.com/JStaRFilms/Chuks-YT-Live_AI.git
cd Chuks-YT-Live_AI
pip install -r requirements.txt
```

### 2. Start Kokoro TTS (Docker)

```bash
docker run -d -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-cpu:latest
```

> 💡 Use `kokoro-fastapi-gpu` if you have an NVIDIA GPU for faster synthesis.

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Required
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=moonshotai/kimi-k2-instruct-0905

# TTS
KOKORO_BASE_URL=http://localhost:8880
KOKORO_VOICE=am_adam          # See voice list below
OUTPUT_DEVICE_INDEX=4         # Your speakers/headphones
MIC_DEVICE_INDEX=1            # Your microphone

# Tuning
AI_COOLDOWN_SECONDS=8         # Seconds between responses
SILENCE_DURATION=2.5          # Silence before processing speech
```

### 4. Find Your Audio Devices

```bash
python scripts/list_devices.py
```

Note the index numbers for your mic and output device.

### 5. Launch

```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### 6. Add to OBS

1. Add a **Browser Source** in OBS
2. URL: `http://localhost:8000/overlay/index.html`
3. Width: `300`, Height: `400`
4. Check "Shutdown source when not visible"

---

## Talking to Chuks

The microphone transcript filter checks for prefixes, including:

| Trigger | Example |
|---------|---------|
| `"Hey Chuks, ..."` | "Hey Chuks, what's the best programming language?" |
| `"Yo Chuks, ..."` | "Yo Chuks, tell me something interesting" |
| `"Chuks, ..."` | "Chuks, explain async await" |

Bare `hey` and `yo` prefixes also match. This is a transcript filter, not a microphone privacy switch.

- [Hotkey](src/hotkey.py): `HOTKEY_TRIGGER` defaults to F9 and queues a prompt for commentary.
- [Chat](src/youtube_chat.py): with `YOUTUBE_VIDEO_ID` set, the poller accepts
  `!ai ` or `!chuks ` followed by a question (case-insensitive commands).
- Both feed the [same bounded queue](src/orchestrator.py); neither forces immediate speech.

---

## Customizing Chuks

### Persona

Edit `config/persona.json` to change Chuks' personality:

```json
{
    "name": "Chuks",
    "personality": "Witty, curious, speaks casually. Loves tech and gaming.",
    "speaking_style": "Short punchy sentences. Max 2-3 sentences per response.",
    "knowledge_context": "You co-host a tech/coding live stream...",
    "rules": [
        "Never claim to be human.",
        "Keep responses under 40 words unless asked to elaborate."
    ]
}
```

### Voice

Set `KOKORO_VOICE` in `.env`. Popular choices:

| Voice | Style |
|-------|-------|
| `am_adam` | Deep, confident male |
| `am_puck` | Playful, energetic male |
| `am_eric` | Casual, friendly male |
| `af_heart` | Warm female (default) |
| `bf_emma` | British female |
| `bm_george` | British male |

> Full list: 65 voices across English, British, French, Hindi, Japanese, Spanish, Chinese. Query `GET /v1/audio/voices` on your Kokoro instance.

---

## Project Structure

```
├── src/
│   ├── main.py           # FastAPI app + lifecycle
│   ├── orchestrator.py    # Queue, context, streaming pipeline
│   ├── llm.py            # Groq LLM (streaming + non-streaming)
│   ├── tts.py            # Kokoro TTS client (connection pooled)
│   ├── stt.py            # Mic capture + Whisper transcription
│   ├── audio.py          # Audio playback via sounddevice
│   └── ws.py             # WebSocket manager for avatar state
├── overlay/
│   ├── index.html        # OBS browser source
│   ├── styles.css        # Avatar animations
│   ├── avatar.js         # State renderer and hosted WebSocket client
│   └── rehearsal.js      # File-only scene using the inline SVG in index.html
├── config/
│   └── persona.json      # Chuks' personality config
├── scripts/
│   ├── start.py          # Service launcher
│   └── list_devices.py   # Audio device scanner
└── requirements.txt
```

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Send text, get response (triggers TTS) |
| `/ws/avatar` | WebSocket | Avatar state updates (`idle` / `thinking` / `talking`) |
| `/overlay/` | GET | OBS avatar overlay page |

### Example

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"text": "Hey Chuks, what do you think about AI?"}'
```

---

## Later work

The original roadmap marked several features as future work. The source also includes
[session storage](src/db.py), [memory tools](scripts/memory_cli.py), the hotkey and chat
paths above, a [startup greeting](src/orchestrator.py) and the [dashboard](dashboard/).
Their presence in the code is not a live integration test.

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Runtime | Python 3.11 |
| Web Framework | FastAPI + Uvicorn |
| LLM | Groq API (any model) |
| Speech-to-Text | Groq Whisper (v3 + v3-turbo rotation) |
| Text-to-Speech | Kokoro TTS (Docker, 65+ voices) |
| Audio I/O | sounddevice + numpy |
| OBS Integration | Browser Source + WebSocket |
| Real-time Comms | FastAPI WebSockets |

---

</details>

## License

MIT — do whatever you want with it.

---

<p align="center">
  Built with ❤️ and a lot of vibe coding by <a href="https://github.com/JStaRFilms">JStaR Films</a>
</p>
