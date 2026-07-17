import base64
import os
import requests

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def transcribe_via_spectrogram(image_path, api_key):
    base64_image = encode_image(image_path)
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # פרומפט ממוקד שמנחה את מודל הראייה לפענח את התדרים לטקסט
    payload = {
        "model": "deepseek-vl", # או הדגם המולטי-מודאלי העדכני ב-API שלך
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Analyze this spectrogram image of a human voice. Decode the acoustic patterns and translate them into the exact Hebrew text spoken in this audio. Output ONLY the transcribed Hebrew text, without explanations."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.1 # טמפרטורה נמוכה לדיוק מקסימלי
    }
    
    print("[*] Sending request to DeepSeek API...")
    response = requests.post("https://api.deepseek.com/v1/chat/completions", headers=headers, json=payload)
    
    if response.status_code == 200:
        result = response.json()
        transcription = result['choices'][0]['message']['content']
        print("\n--- Transcription Result ---")
        print(transcription)
        return transcription
    else:
        print(f"[-] Error: {response.status_code}")
        print(response.text)
        return None

# הפעלה — מפתח נקרא ממשתנה סביבה, לא כתוב בקוד
API_KEY = os.environ["DEEPSEEK_API_KEY"]
transcribe_via_spectrogram("speech_spectrogram.png", API_KEY)