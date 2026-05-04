import logging

from aiogram import Bot, F, Router
from aiogram.types import BufferedInputFile, Message

from app.bot.services import concierge_service
from app.bot.services.schemas import Breakdown

logger = logging.getLogger(__name__)
router = Router()


def _escape_markdown(s: str) -> str:
    return s.replace("\\", "\\\\").replace("`", "\\`")


async def _send_breakdown(message: Message, breakdown: Breakdown) -> None:
    json_str = breakdown.model_dump_json(indent=2)
    file = BufferedInputFile(json_str.encode("utf-8"), filename="breakdown.json")
    await message.answer_document(file, caption="📦 Разбор для CRM")
    await message.answer(
        f"```json\n{_escape_markdown(json_str)}\n```",
        parse_mode="MarkdownV2",
    )


@router.message(F.voice)
async def voice_handler(message: Message, bot: Bot):
    notice = await message.answer("Распознаю...")
    try:
        voice_io = await bot.download(message.voice)
        voice_bytes = voice_io.read()
        result = await concierge_service.process_voice(voice_bytes)
        if result.transcript:
            await message.answer(result.transcript)
        await _send_breakdown(message, result.breakdown)
    except Exception:
        logger.exception("voice processing failed")
        await message.answer("Не получилось обработать, попробуйте ещё раз.")
    finally:
        try:
            await notice.delete()
        except Exception:
            pass


@router.message(F.text & ~F.text.startswith("/"))
async def text_handler(message: Message):
    notice = await message.answer("Разбираю...")
    try:
        result = await concierge_service.process_text(message.text)
        await _send_breakdown(message, result.breakdown)
    except Exception:
        logger.exception("text processing failed")
        await message.answer("Не получилось обработать, попробуйте ещё раз.")
    finally:
        try:
            await notice.delete()
        except Exception:
            pass
