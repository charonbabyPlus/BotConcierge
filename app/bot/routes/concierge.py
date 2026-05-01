from aiogram import Bot, Router, F
from aiogram.types import Message

router = Router()

@router.message(F.voice)
async def voice_handler(message: Message, bot: Bot):
    await message.answer("Распознаю...")
    
    file = await bot.get_file(message.voice.file_id)
    voice_io = await bot.download_file(file.file_path)
    voice_bytes = voice_io.read()

