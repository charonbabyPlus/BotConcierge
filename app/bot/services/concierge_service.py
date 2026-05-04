import re
from dataclasses import dataclass
from typing import Optional

from app.bot.services.gemini_client import breakdown_text, transcribe_voice
from app.bot.services.schemas import Breakdown

SPEAKER_RE = re.compile(r"^S(\d+)\s*\[", re.MULTILINE)


@dataclass
class ConciergeResult:
    breakdown: Breakdown
    transcript: Optional[str] = None


def _format_transcript(raw: str) -> str:
    speakers = {m.group(1) for m in SPEAKER_RE.finditer(raw)}
    count = len(speakers) or 1
    return f"✅ Расшифровка (спикеров: {count}):\n\n{raw}\n\n📝 Разбираю на задачи:"


async def process_voice(audio_bytes: bytes) -> ConciergeResult:
    raw = await transcribe_voice(audio_bytes)
    transcript = _format_transcript(raw)
    breakdown = await breakdown_text(raw)
    return ConciergeResult(breakdown=breakdown, transcript=transcript)


async def process_text(text: str) -> ConciergeResult:
    breakdown = await breakdown_text(text)
    return ConciergeResult(breakdown=breakdown)
