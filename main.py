from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import Optional
from dotenv import load_dotenv
import helper.llm as llm
import helper.tts as tts
import helper.stt as stt
import os
import uvicorn

load_dotenv()

app = FastAPI()

# Allowed audio MIME types
AUDIO_TYPES = ["application/octet-stream", "audio/wav"]


@app.get("/")
async def root():
    """Root endpoint to verify API is running."""
    return {"message": "Welcome to the LLM Audio Processing API"}


@app.post("/init")
async def init():
    """Initialize LLM and STT models."""
    try:
        llm.llm_init()
        stt.init_stt()
        return {"status": "ok"}
    except Exception as e:
        print(f"❌ Error during initialization: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/process")
async def process_command(
    text: Optional[str] = Form(None),
    audio: Optional[UploadFile] = File(None)
):
    """
    Process either text or audio input.
    - If text is provided, runs LLM → TTS.
    - If audio is provided, runs STT → LLM → TTS.
    """
    response = {"received_input": {}}
    print("📩 Received request at /process")

    try:
        # ---- TEXT INPUT ----
        if text:
            print("📝 Processing text input...")
            response["received_input"]["text"] = text

            llm_response = await llm.chat(text)
            print(f"🧠 LLM response: {llm_response}")

            await tts.speak(llm_response)
            response["llm_response"] = llm_response

        # ---- AUDIO INPUT ----
        if audio:
            print(f"🎧 Received audio: {audio.filename}, type={audio.content_type}")

            if audio.content_type not in AUDIO_TYPES:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid audio file type. Must be .wav or .raw"
                )

            # Save audio file
            save_dir = os.path.join(os.path.dirname(__file__), "received_audio")
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, audio.filename)

            audio_data = await audio.read()
            with open(save_path, "wb") as f:
                f.write(audio_data)

            print(f"✅ Audio saved at: {save_path}")

            # Transcribe audio
            result = await stt.transcribe(save_path)
            print(f"🗣️ Transcription: {result}")

            # Process with LLM
            llm_response = await llm.chat(result)
            print(f"🤖 LLM response: {llm_response}")

            # Generate speech output
            await tts.speak(llm_response)

            # Record metadata
            response["received_input"]["audio"] = {
                "filename": audio.filename,
                "content_type": audio.content_type,
                "size": len(audio_data),
                "saved_path": save_path
            }
            response["transcription"] = result
            response["llm_response"] = llm_response

        # ---- NO INPUT ----
        if not text and not audio:
            raise HTTPException(status_code=400, detail="No text or audio input provided.")

        # ✅ Always return 200 OK if no exceptions
        print("✅ Response successfully processed.")
        return {"status": "ok", "data": response}

    except HTTPException as e:
        raise e  # Proper FastAPI error handling
    except Exception as e:
        print(f"❌ Error in /process: {e}")
        response["error"] = str(e)
        return {"status": "error", "data": response}


if __name__ == "__main__":
    # Run the server
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
