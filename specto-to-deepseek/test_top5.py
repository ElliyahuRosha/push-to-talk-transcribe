import base64
import json
import os
import time
import requests

API_KEY = os.environ["OPENROUTER_API_KEY"]

MODELS = [
    "mistralai/voxtral-small-24b-2507",
    "openai/gpt-audio",
    "google/gemini-3.1-pro-preview",
    "google/gemini-3.1-pro-preview-customtools",
    "google/gemini-2.5-pro",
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
    entry = {}
    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json=payload,
            timeout=120,
        )
        if r.status_code == 200:
            data = r.json()
            entry["ok"] = True
            entry["text"] = data["choices"][0]["message"]["content"]
            entry["usage"] = data.get("usage")
            gen_id = data.get("id")
            entry["generation_id"] = gen_id
            if gen_id:
                time.sleep(1.5)
                gr = requests.get(
                    "https://openrouter.ai/api/v1/generation",
                    headers={"Authorization": f"Bearer {API_KEY}"},
                    params={"id": gen_id},
                    timeout=30,
                )
                if gr.status_code == 200:
                    entry["cost_detail"] = gr.json().get("data")
                else:
                    entry["cost_detail_error"] = f"{gr.status_code}: {gr.text[:200]}"
        else:
            entry["ok"] = False
            entry["error"] = f"{r.status_code}: {r.text[:400]}"
    except Exception as e:
        entry["ok"] = False
        entry["error"] = str(e)
    results[model] = entry
    print(f"=== {model} ===")
    print(json.dumps(entry, ensure_ascii=False, indent=2))
    print()

with open("top5_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
