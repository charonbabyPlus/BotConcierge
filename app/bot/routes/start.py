from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()

@router.message(Command('start'))
async def start_command(message: Message):
    await message.answer(
        f"Привет, {message.from_user.full_name}!\n"
        "Я бот консьерж"
    )
@router.message(Command('help'))
async def help_command(message: Message):
    text = (
        "<b>Как работает:</b>\n\n"
        " 1. Шлёте текст или голосовое с тем, что нужно сделать.\n"
        " 2. Я расшифровываю голос и разбираю смысл.\n"
        " 3. Возвращаю структурированный список задач.\n\n"
        "Команды: <code>/start</code>, <code>/help</code>\n\n"
    )
    await message.answer(text, parse_mode="HTML")
