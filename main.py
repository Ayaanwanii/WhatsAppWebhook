from fastapi import FastAPI, Request, BackgroundTasks
from utils import send_message, download_audio
from model import response_from_gemini, audio_to_text
import os

app = FastAPI()

@app.get("/")
async def health():
    return {"status": "ok"}


def handle_text(number: str, text: str):
    try:
        reply = response_from_gemini(text)
        send_message(number, reply)
    except Exception as e:
        print("handle_text error:", e)


def handle_audio(number: str, audio_url: str):
    audio_message = None
    try:
        audio_message = download_audio(audio_url)
        if audio_message:
            text = audio_to_text(audio_message)
            reply = response_from_gemini(text)
            send_message(number, reply)
        else:
            print("download_audio returned None")
    except Exception as e:
        print("handle_audio error:", e)
    finally:
        try:
            if audio_message and os.path.exists(audio_message):
                os.remove(audio_message)
        except Exception as e:
            print("cleanup error:", e)


@app.post("/message")
async def reply(request: Request, background_tasks: BackgroundTasks):
    twilio_request = await request.form()
    print(twilio_request)
    text_message = (twilio_request.get("Body") or "").strip()
    number = (twilio_request.get("From") or "").replace("whatsapp:", "")
    print(number, text_message)
    audio_url = twilio_request.get("MediaUrl0") or ""

    if text_message:
        background_tasks.add_task(handle_text, number, text_message)
    if audio_url:
        background_tasks.add_task(handle_audio, number, audio_url)

    # Return immediately to avoid webhook timeouts
    return ""
