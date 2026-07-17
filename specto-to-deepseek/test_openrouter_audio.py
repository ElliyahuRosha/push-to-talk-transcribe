import base64
import json
import os
import requests

API_KEY = os.environ["OPENROUTER_API_KEY"]

MODELS = [
    "meta/muse-spark-1.1",
    "google/gemini-3.5-flash",
    "google/gemini-3.1-flash-lite",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "google/gemini-pro-latest",
    "google/gemini-flash-latest",
    "xiaomi/mimo-v2.5",
    "google/gemini-3.1-flash-lite-preview",
    "google/gemini-3.1-pro-preview-customtools",
    "google/gemini-3.1-pro-preview",
    "openai/gpt-audio",
    "openai/gpt-audio-mini",
    "google/gemini-3-flash-preview",
    "mistralai/voxtral-small-24b-2507",
    "google/gemini-2.5-flash-lite",
    "google/gemini-2.5-flash",
    "google/gemini-2.5-pro",
    "google/gemini-2.5-pro-preview",
    "google/gemini-2.5-pro-preview-05-06",
    "openrouter/auto",
]

with open("audio_test.wav", "rb") as f:
    b64_audio = base64.b64encode(f.read()).decode("utf-8")

PROMPT = "Transcribe the exact Hebrew speech in this audio. Output ONLY the transcribed Hebrew text, no explanations."

results = {}
for model in MODELS:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {"type": "input_audio", "input_audio": {"data": b64_audio, "format": "wav"}},
                ],
            }
        ],
    }
    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json=payload,
            timeout=60,
        )
        if r.status_code == 200:
            data = r.json()
            text = data["choices"][0]["message"]["content"]
            results[model] = {"ok": True, "text": text}
        else:
            results[model] = {"ok": False, "error": f"{r.status_code}: {r.text[:300]}"}
    except Exception as e:
        results[model] = {"ok": False, "error": str(e)}
    print(f"=== {model} ===")
    print(results[model])
    print()

with open("openrouter_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
