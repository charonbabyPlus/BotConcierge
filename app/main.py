import os
from dotenv import load_dotenv
from app.bot.bot import create_bot
from app.bot.dp import create_dispatcher
from fastapi import FastAPI, Request
from aiogram.types import Update
from contextlib import asynccontextmanager
load_dotenv()

bot = create_bot(os.getenv("BOT_TOKEN"))
dp = create_dispatcher()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await bot.set_webhook(os.getenv("WEBHOOK_URL"))
    try:
        yield
    finally:
        await bot.delete_webhook()
        await bot.session.close()

# @app.on_event("startup")
# async def on_startup():
#     await bot.set_webhook(os.getenv("WEBHOOK_URL"))

# @app.on_event("shutdown")
# async def on_shutdown():
#     await bot.delete_webhook()
#     await bot.session.close()

app = FastAPI(lifespan=lifespan)

@app.post('/webhook')
async def webhook(request: Request):
    update = Update.model_validate(await request.json(), context={"bot" : bot})
    await dp.feed_update(bot, update)
    return {"ok": True}