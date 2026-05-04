import logging

from aiogram import Bot, F, Router
from aiogram.types import Message

from app.bot.services import concierge_service

logger = logging.getLogger(__name__)
router = Router()


@router.message(F.voice)
async def voice_handler(message: Message, bot: Bot):
    notice = await message.answer("Распознаю...")
    try:
        voice_io = await bot.download(message.voice)
        voice_bytes = voice_io.read()
        result = await concierge_service.transcribe(voice_bytes)
        await message.answer(result)
    except Exception:
        logger.exception("voice transcription failed")
        await message.answer("Не получилось распознать, попробуйте ещё раз.")
    finally:
        try:
            await notice.delete()
        except Exception:
            pass
