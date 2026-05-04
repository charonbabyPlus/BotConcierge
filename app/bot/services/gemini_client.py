import asyncio
from datetime import datetime, timedelta, timezone

from google import genai
from google.genai import types

from app.bot.services.prompts import load_prompt
from app.bot.services.schemas import Breakdown
from app.config import settings

MOSCOW_TZ = timezone(timedelta(hours=3))

_cached_client: genai.Client | None = None


def _client() -> genai.Client:
    global _cached_client
    if _cached_client is None:
        _cached_client = genai.Client(api_key=settings.gemini_api_key)
    return _cached_client


async def transcribe_voice(audio_bytes: bytes, mime: str = "audio/ogg") -> str:
    prompt = load_prompt("voice_transcribe")

    response = await asyncio.to_thread(
        _client().models.generate_content,
        model=settings.gemini_model,
        contents=[
            prompt,
            types.Part.from_bytes(data=audio_bytes, mime_type=mime),
        ],
    )
    return (response.text or "").strip()


async def breakdown_text(text: str) -> Breakdown:
    template = load_prompt("concierge_breakdown")
    now = datetime.now(MOSCOW_TZ)
    prompt = template.format(current_datetime=now.isoformat())

    response = await asyncio.to_thread(
        _client().models.generate_content,
        model=settings.gemini_model,
        contents=[prompt, text],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Breakdown,
        ),
    )
    if response.parsed is None:
        raise RuntimeError(f"Gemini returned non-JSON response: {response.text!r}")
    return response.parsed
