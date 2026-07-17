#!/usr/bin/env python3
"""Hold space 1.5s -> record mic -> transcribe via OpenRouter gpt-audio -> append to ~/Desktop/tmp.txt"""
import base64
import os
import subprocess
import threading
import time
from pathlib import Path
from pynput import keyboard
import requests

HOLD_SECONDS = 0.75
OUT_FILE = Path.home() / "Desktop" / "tmp.txt"
WAV_FILE = "/tmp/hold-space-recording.wav"
KEY_FILE = Path.home() / ".config" / "hold-space-transcribe" / "api_key"
# env var wins for interactive/manual runs; setup.sh writes KEY_FILE for autostart, where no shell has exported anything
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY") or KEY_FILE.read_text().strip()
SYSTEM_PROMPT = (
    "You are a raw speech-to-text transcription engine, not a chat assistant. "
    "Output ONLY the exact words spoken in the audio, verbatim, in Hebrew. "
    "Never add a preamble, acknowledgment, explanation, or quotation marks. "
    "Never say things like 'here is the transcription'. Your entire response IS the transcript, nothing else."
)
PROMPT = "Transcribe this audio."

press_time = None
recording_proc = None
armed_timer = None


def notify(msg):
    subprocess.run(["notify-send", "-t", "1500", "Transcribe", msg])


def start_recording():
    global recording_proc
    recording_proc = subprocess.Popen(
        ["arecord", "-f", "cd", "-t", "wav", WAV_FILE],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    notify("🔴 מקליט...")


def stop_and_transcribe():
    global recording_proc
    if recording_proc is None:
        return
    recording_proc.terminate()
    recording_proc.wait()
    recording_proc = None
    notify("מתמלל...")
    text = transcribe(WAV_FILE)
    with open(OUT_FILE, "a") as f:
        f.write(text + "\n")
    subprocess.run(["xdotool", "type", "--clearmodifiers", "--", text])  # pastes at wherever the cursor is; no-op if nothing focused
    notify("נשמר ל-tmp.txt")


def transcribe(wav_path):
    with open(wav_path, "rb") as f:
        b64_audio = base64.b64encode(f.read()).decode("utf-8")
    r = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"},
        json={
            "model": "openai/gpt-audio",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": PROMPT},
                        {"type": "input_audio", "input_audio": {"data": b64_audio, "format": "wav"}},
                    ],
                },
            ],
        },
        timeout=60,
    )
    if r.status_code != 200:
        return f"[transcribe error {r.status_code}: {r.text[:200]}]"
    return r.json()["choices"][0]["message"]["content"].strip()


def on_press(key):
    global press_time, armed_timer
    if key == keyboard.Key.space and press_time is None:
        press_time = time.time()

        def check():
            if press_time is not None and time.time() - press_time >= HOLD_SECONDS and recording_proc is None:
                start_recording()

        armed_timer = threading.Timer(HOLD_SECONDS, check)
        armed_timer.start()


def on_release(key):
    global press_time
    if key == keyboard.Key.space:
        held = press_time is not None and (time.time() - press_time) >= HOLD_SECONDS
        press_time = None
        if held and recording_proc is not None:
            stop_and_transcribe()


with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()
