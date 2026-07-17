import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
import subprocess
import os

def audio_to_spectrogram(audio_path, output_image_path):
    temp_wav = "temp_converted.wav"
    try:
        print(f"[*] Converting {audio_path} to WAV via ffmpeg...")
        
        # המרה מהירה של כל פורמט (ogg, mp3, m4a) ל-WAV ב-16kHz, ערוץ יחיד (mono)
        # -y דורס קובץ קיים, -v quiet מונע פלטים מיותרים לטרמינל
        subprocess.run([
            'ffmpeg', '-y', '-v', 'quiet', 
            '-i', audio_path, 
            '-ar', '16000', 
            '-ac', '1', 
            temp_wav
        ], check=True)
        
        print(f"[*] Processing temporary WAV...")
        sample_rate, data = wavfile.read(temp_wav)
        
        # יצירת הספקטרוגרמה
        plt.figure(figsize=(12, 6))
        plt.specgram(data, Fs=sample_rate, cmap='viridis')
        
        # ניקוי צירים כדי שהמודל יתמקד רק במידע האקוסטי
        plt.axis('off')
        plt.subplots_adjust(left=0, right=1, bottom=0, top=1)
        
        # שמירה כתמונה ברזולוציה אופטימלית
        plt.savefig(output_image_path, bbox_inches='tight', pad_inches=0, dpi=150)
        plt.close()
        print(f"[+] Spectrogram saved to: {output_image_path}")

    except subprocess.CalledProcessError as e:
        print(f"[-] ffmpeg conversion failed. Make sure ffmpeg is installed. Error: {e}")
    except Exception as e:
        print(f"[-] Error during processing: {e}")
    finally:
        # ניקוי הקובץ הזמני מהדיסק
        if os.path.exists(temp_wav):
            os.remove(temp_wav)

# הרצה על הקובץ שלך
audio_to_spectrogram("audio_2026-07-17_12-30-01.ogg", "speech_spectrogram.png")