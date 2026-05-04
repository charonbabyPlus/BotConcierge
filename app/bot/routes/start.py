from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
router = Router()

HELP_TEXT = (
    "<b>Как работает:</b>\n\n"
    " 1. Шлёте текст или голосовое с тем, что нужно сделать.\n"
    " 2. Я расшифровываю голос и разбираю смысл.\n"
    " 3. Возвращаю структурированный список задач.\n\n"
    "Команды: /start, /help"
)

START_KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="ℹ️ Что я умею", callback_data="show_help")],
    ],
)


@router.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        f"Привет, {message.from_user.full_name}!\nЯ бот консьерж",
        reply_markup=START_KEYBOARD,
    )


@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(HELP_TEXT, parse_mode="HTML")


@router.callback_query(F.data == "show_help")
async def show_help_callback(callback: CallbackQuery):
    await callback.message.answer(HELP_TEXT, parse_mode="HTML")
