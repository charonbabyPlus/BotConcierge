import re

from app.bot.services.gemini_client import transcribe_voice

SPEAKER_RE = re.compile(r"^S(\d+)\s*\[", re.MULTILINE)


async def transcribe(audio_bytes: bytes) -> str:
    raw = await transcribe_voice(audio_bytes)
    speakers = {m.group(1) for m in SPEAKER_RE.finditer(raw)}
    count = len(speakers) or 1
    return f"✅ Расшифровка (спикеров: {count}):\n\n{raw}"
