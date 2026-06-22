"""
Echo Bot — used to verify Telegram connectivity without any LLM calls.
Echoes every message back and responds to /start and /help.
"""
import logging
import os
from aiogram import Bot, Dispatcher, executor, types
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher(bot)


@dp.message_handler(commands=["start", "help"])
async def start(message: types.Message):
    await message.reply(
        "👋 Hi! I'm the *Echo Bot* — I'll repeat everything you say.\n"
        "Use me to verify your Telegram bot token is working before connecting an LLM.",
        parse_mode="Markdown",
    )


@dp.message_handler()
async def echo(message: types.Message):
    await message.answer(f"🔁 {message.text}")


if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
