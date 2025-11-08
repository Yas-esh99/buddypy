import json
import wave
import os
from vosk import Model, KaldiRecognizer

# Initialize model once
model = None

def init_stt():
    global model
    model_path = os.path.join(os.path.dirname(__file__), '..', 'vosk-model-en-in-0.5')
    print("Loading Vosk model from:", model_path)
    model = Model(model_path)

async def transcribe(file_path: str) -> str:
    global model
    if model is None:
        init_stt()

    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".wav":
        # ---- WAV input ----
        wf = wave.open(file_path, "rb")
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
            raise ValueError("WAV must be mono, 16-bit, 16kHz PCM.")
        rec = KaldiRecognizer(model, wf.getframerate())

        result = ""
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if rec.AcceptWaveform(data):
                res = json.loads(rec.Result())
                result += res.get('text', '') + " "

        final_res = json.loads(rec.FinalResult())
        result += " " + final_res.get('text', '')
        wf.close()

    elif ext == ".raw":
        # ---- RAW input ----
        # Assuming raw file is 16-bit PCM, mono, 16kHz
        with open(file_path, "rb") as f:
            data = f.read()

        rec = KaldiRecognizer(model, 16000)
        result = ""

        # process in chunks
        chunk_size = 4000
        for i in range(0, len(data), chunk_size):
            chunk = data[i:i+chunk_size]
            if rec.AcceptWaveform(chunk):
                res = json.loads(rec.Result())
                result += res.get('text', '') + " "

        final_res = json.loads(rec.FinalResult())
        result += " " + final_res.get('text', '')

    else:
        raise ValueError("Unsupported file format. Only .wav and .raw are supported.")

    return result.strip()

# Example usage:
# import asyncio
# print(asyncio.run(transcribe("audio.wav")))
# print(asyncio.run(transcribe("audio.raw")))
