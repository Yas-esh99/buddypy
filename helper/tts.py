
import edge_tts

async def speak(text: str, voice: str = "en-US-JennyNeural", filename: str = "output.mp3"):

    communicate = edge_tts.Communicate(text, voice=voice)
    await communicate.save(filename)