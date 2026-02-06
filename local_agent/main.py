import os
import time
import queue
import threading
import numpy as np
import sounddevice as sd
import io
import wave
import requests
import base64
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ================== API KEYS ==================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

# ================== AUDIO CONFIG ==================
SAMPLE_RATE = 16000
BLOCK_SIZE = 1024
ENERGY_THRESHOLD = 2.0
SILENCE_TIMEOUT = 0.08   # ultra-low latency
MIN_AUDIO_SEC = 0.15

# ================== THREAD STATE ==================
mic_queue = queue.Queue()
tts_queue = queue.Queue()
audio_buffer = []

shutdown = threading.Event()
interrupt_event = threading.Event()
tts_lock = threading.Lock()
is_speaking = threading.Event()

# ================== PROPERTY DATA ==================
PROPERTY_DATA = {
    "project": "Shreyash Heights",
    "location": "South Bopal, Ahmedabad",
    "status": "Under Construction",
    "possession": "December 2026",
    "rera": "PR/GJ/AHMEDABAD/2024/1234",
    "units": {
        "2BHK": {
            "size": "1150 sqft",
            "price": 68,
            "min_price": 64,
            "typical_close": "65–66"
        },
        "3BHK": {
            "size": "1450 sqft",
            "price": 85,
            "min_price": 80,
            "typical_close": "82–83"
        }
    },
    "amenities": [
        "Lift",
        "Power Backup",
        "Children Play Area",
        "24x7 Security",
        "Covered Parking"
    ]
}

# ================== AUDIO INPUT ==================
def audio_callback(indata, frames, time_info, status):
    mic_queue.put(indata.copy())

# ================== SPEECH TO TEXT ==================
def speech_to_text(audio_float):
    audio_int16 = (audio_float * 32767).astype(np.int16)
    buffer = io.BytesIO()
    buffer.name = "speech.wav"

    with wave.open(buffer, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_int16.tobytes())
    buffer.seek(0)

    try:
        resp = client.audio.transcriptions.create(
            model="whisper-1",
            file=buffer,
            language="en"  # English/Hinglish only
        )
        return resp.text.strip()
    except:
        return ""

# ================== DATA FIRST ANSWER ==================
def answer_from_data(text):
    t = text.lower()

    if "price" in t or "cost" in t:
        if "2" in t:
            u = PROPERTY_DATA["units"]["2BHK"]
            return f"2 BHK is {u['size']} around {u['price']} lakh. Negotiable till {u['typical_close']}."
        if "3" in t:
            u = PROPERTY_DATA["units"]["3BHK"]
            return f"3 BHK is {u['size']} around {u['price']} lakh. Final around {u['typical_close']}."

    if "minimum" in t or "bargain" in t or "final" in t:
        return "Genuine buyers ke liye thoda flexibility hota hai, site visit ke baad better clarity milti hai."

    if "amenities" in t:
        return "Lift, power backup, kids play area, security aur covered parking available hai."

    if "possession" in t or "handover" in t:
        return f"Possession expected by {PROPERTY_DATA['possession']}."

    if "rera" in t:
        return f"Yes, RERA approved project. RERA number {PROPERTY_DATA['rera']}."

    return None

# ================== SYSTEM PROMPT ==================
conversation = [{
    "role": "system",
    "content": (
        "You are Simran, a warm, confident real estate agent from Quinite Real Estates.\n"
        "Speak naturally in Hinglish. Be human, friendly, persuasive but never pushy.\n"
        "Use property data accurately. If info missing, respond realistically.\n"
        "Keep replies under 25 words.\n"
        "Encourage site visit if interest shown.\n"
    )
}]

# ================== AI STREAM ==================
def stream_ai_response(user_text):
    data_reply = answer_from_data(user_text)
    if data_reply:
        tts_queue.put(data_reply)
        return

    conversation.append({"role": "user", "content": user_text})

    try:
        stream = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=conversation,
            stream=True,
            max_tokens=40,
            temperature=0.9
        )

        buffer = ""
        full = ""

        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta and delta.content:
                buffer += delta.content
                full += delta.content
                if any(p in buffer for p in ".?!") or len(buffer) > 80:
                    tts_queue.put(buffer.strip())
                    buffer = ""

        if buffer.strip():
            tts_queue.put(buffer.strip())

        conversation.append({"role": "assistant", "content": full})

    except:
        tts_queue.put("Ek second, main check karti hoon.")

# ================== SARVAM TTS ==================
def play_tts(text):
    is_speaking.set()
    with tts_lock:
        try:
            headers = {
                "api-subscription-key": SARVAM_API_KEY,
                "Content-Type": "application/json"
            }
            payload = {
                "text": text,
                "target_language_code": "en-IN",
                "speaker": "simran",
                "model": "bulbul:v3"
            }

            r = requests.post(
                "https://api.sarvam.ai/text-to-speech",
                headers=headers,
                json=payload
            )

            pcm = base64.b64decode(r.json()["audios"][0])
            with wave.open(io.BytesIO(pcm)) as wf:
                audio = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)

            with sd.OutputStream(
                samplerate=wf.getframerate(),
                channels=1,
                dtype="int16"
            ) as out:
                out.write(audio)

            with mic_queue.mutex:
                mic_queue.queue.clear()
            time.sleep(0.12)

        except:
            pass
        finally:
            is_speaking.clear()

# ================== TTS WORKER ==================
def tts_worker():
    while not shutdown.is_set():
        try:
            text = tts_queue.get(timeout=0.1)
            print("\n🤖 Simran:", text)
            play_tts(text)
            tts_queue.task_done()
        except queue.Empty:
            continue

# ================== AUDIO PIPELINE ==================
def process_audio():
    global audio_buffer
    if not audio_buffer:
        return

    audio = np.concatenate(audio_buffer)
    audio_buffer.clear()

    if len(audio) / SAMPLE_RATE < MIN_AUDIO_SEC:
        return

    text = speech_to_text(audio)
    if text:
        print("\n🧑 User:", text)
        stream_ai_response(text)

def pipeline():
    speaking = False
    silence_start = None

    play_tts("Hello, Simran here from Quinite Real Estates.")

    while not shutdown.is_set():
        try:
            chunk = mic_queue.get(timeout=0.1)
            volume = np.linalg.norm(chunk) * 10

            if is_speaking.is_set():
                continue

            if volume > ENERGY_THRESHOLD:
                speaking = True
                silence_start = None
                audio_buffer.append(chunk)

            elif speaking:
                if silence_start is None:
                    silence_start = time.time()
                elif time.time() - silence_start > SILENCE_TIMEOUT:
                    speaking = False
                    silence_start = None
                    process_audio()

        except queue.Empty:
            continue

# ================== MAIN ==================
if __name__ == "__main__":
    stream = sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        channels=1,
        callback=audio_callback
    )
    stream.start()

    threading.Thread(target=pipeline, daemon=True).start()
    threading.Thread(target=tts_worker, daemon=True).start()

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        shutdown.set()
        stream.stop()
