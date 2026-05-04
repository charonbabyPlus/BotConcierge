import asyncio
import os

from google import genai
from google.genai import types

from app.bot.services.prompts import load_prompt

DEFAULT_MODEL = "gemini-2.5-flash"

_cached_client: genai.Client | None = None


def _client() -> genai.Client:
    global _cached_client
    if _cached_client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        _cached_client = genai.Client(api_key=api_key)
    return _cached_client


async def transcribe_voice(audio_bytes: bytes, mime: str = "audio/ogg") -> str:
    prompt = load_prompt("voice_transcribe")
    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)

    response = await asyncio.to_thread(
        _client().models.generate_content,
        model=model,
        contents=[
            prompt,
            types.Part.from_bytes(data=audio_bytes, mime_type=mime),
        ],
    )
    return (response.text or "").strip()
