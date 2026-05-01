#фабрика диспатчера

from aiogram import Dispatcher
from app.bot.routes import start, concierge

def create_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(concierge.router)
    return dp