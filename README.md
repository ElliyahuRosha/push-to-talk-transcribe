# push-to-talk-transcribe

Hold Space for 0.75 seconds, speak, release — your speech is transcribed and:

1. appended to `~/Desktop/tmp.txt`
2. typed out wherever your text cursor currently is

Runs as a background daemon system-wide (not tied to any single window), triggered by a global hotkey.

> **Linux only.** Built and tested on Kali/Debian with X11 (`xdotool`, `pynput`'s X11 backend, ALSA). Will not work on Wayland or macOS/Windows without changes.
>
> **Transcription model is currently hardcoded** to `openai/gpt-audio` via [OpenRouter](https://openrouter.ai) — chosen after benchmarking it against Voxtral, Gemini 2.5/3.1 Pro, and local `whisper.cpp` on real Hebrew audio; it was both the most accurate and reasonably priced. There's no other backend wired in right now (no local/offline mode, no other provider).
>
> **Only auth method supported: an OpenRouter API key.** No OpenAI-direct key, no other provider keys — `setup.sh` will ask for an OpenRouter key specifically.

## Technology Stack

- **Python 3** — `pynput` (global keyboard hook via X11), `requests` (HTTP)
- **ALSA** (`arecord`) — microphone capture
- **xdotool** — simulates keystrokes to paste the transcript at the cursor
- **libnotify** (`notify-send`) — on-screen recording/status indicator
- **OpenRouter API** (`openai/gpt-audio`) — the actual speech-to-text model

No build step, no package.json/requirements.txt — everything is either Python stdlib or a system package installed by `setup.sh`.

## Architecture

```
 hold Space (X11 key events)
        │
        ▼
 pynput.Listener  ──0.75s──▶  arecord (mic → /tmp/hold-space-recording.wav)
        │                              │
      release                          ▼
        │                     stop arecord, base64-encode wav
        ▼                              │
                                        ▼
                      POST /chat/completions (OpenRouter, openai/gpt-audio)
                      system prompt forces raw-transcript-only output
                              (gpt-audio is a chat model, not a
                               dedicated ASR endpoint — without this
                               it adds conversational preambles)
                                        │
                                        ▼
                     append to ~/Desktop/tmp.txt  +  xdotool type at cursor
```

Single-file daemon, no server, no database, no queue — one process, one global key listener, one HTTP call per recording.

## Getting Started

### Prerequisites

- Linux with X11 (not Wayland)
- A working microphone
- An [OpenRouter](https://openrouter.ai/settings/keys) account with API credit

### Install

```bash
git clone https://github.com/ElliyahuRosha/push-to-talk-transcribe.git
cd push-to-talk-transcribe
bash setup.sh
```

`setup.sh`:
- installs `python3-pynput`, `alsa-utils`, `libnotify-bin`, `xdotool` via `apt`
- prompts for your OpenRouter API key and stores it at `~/.config/hold-space-transcribe/api_key` (mode `600`)
- registers an XDG autostart entry (`~/.config/autostart/hold-space-transcribe.desktop`) so the daemon launches on next login

### Run immediately (without logging out)

```bash
python3 hold-space-transcribe.py &
```

### Usage

Hold **Space** for ≥0.75s anywhere on the desktop, speak, release. A notification shows recording/transcribing status. The transcript lands in `~/Desktop/tmp.txt` and is typed at whatever text field currently has focus (no-op if nothing does).

## Project Structure

```
hold-space-transcribe.py   # the daemon — everything lives in this one file
setup.sh                   # first-run installer / autostart wiring
specto-to-deepseek/        # earlier experiment (spectrogram image → vision model
                            # "transcription"); kept for reference, NOT used by
                            # the daemon — see below
```

### About `specto-to-deepseek/`

An earlier, abandoned approach: render the audio as a spectrogram PNG and ask a
vision-language model to "read" it as speech. Confirmed as a dead end — the
target DeepSeek endpoint doesn't even accept image input for that model, and
more fundamentally, vision models aren't trained to decode spectrograms as
phonetic content. Left in the repo as a documented negative result, not
imported or referenced by `hold-space-transcribe.py`.

## Key Features

- Global hotkey, works regardless of which window has focus
- Debounces X11 key-autorepeat so one physical hold fires exactly one transcription
- Handles Hebrew/English code-switching mid-sentence (inherent to the underlying model, not custom logic)
- Paste-at-cursor **and** a persistent append-only log (`tmp.txt`) — never silently lose a transcript even if the target field was wrong
- Retries once on a transient OpenRouter 403 before giving up

## Configuration

| What | Where |
|---|---|
| Hold threshold | `HOLD_SECONDS` constant in `hold-space-transcribe.py` (default `0.75`) |
| Output file | `OUT_FILE` constant (default `~/Desktop/tmp.txt`) |
| API key | `~/.config/hold-space-transcribe/api_key`, or `OPENROUTER_API_KEY` env var (takes priority) |
| Transcription language | `SYSTEM_PROMPT` constant — currently forces Hebrew output ("...verbatim, **in Hebrew**") |

No config file/CLI flags yet — edit the constants directly.

### Changing the transcription language

`SYSTEM_PROMPT` explicitly instructs the model to output Hebrew, always — this isn't language auto-detection. It's intentional for this fork's use case (Hebrew with occasional English code-switching, which the model handles natively — see Key Features). **If you speak another language, transcripts will come out wrong**: the model will try to force Hebrew onto audio that isn't Hebrew, instead of transcribing your language faithfully.

To transcribe in your own language (or auto-detect), edit `SYSTEM_PROMPT` in `hold-space-transcribe.py` and remove `"in Hebrew"` — the model will then transcribe verbatim in whatever language it detects.

## Known Limitations

- X11 only (no Wayland support)
- Single hardcoded model/provider (OpenRouter + `openai/gpt-audio`)
- Every recording costs money (OpenRouter usage-based billing) — there's no free/local fallback
- Mic gain is not auto-calibrated; if transcripts come back as fluent but unrelated sentences, check for clipping first (`amixer -c 0 sget Capture` / `alsamixer`) — a saturated input signal is a known way to make the model hallucinate plausible-sounding nonsense instead of transcribing

## License

Not specified.
