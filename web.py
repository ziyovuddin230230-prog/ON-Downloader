import os
import asyncio
import threading
import logging

from flask import Flask
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters
)

from bot import start, help_command, handle_link

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

async def telegram_bot():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link)
    )

    await application.initialize()
    await application.start()
    await application.updater.start_polling()

    logging.info("ON Downloader bot ishga tushdi!")

    await asyncio.Event().wait()

def start_bot():
    asyncio.run(telegram_bot())

threading.Thread(
    target=start_bot,
    daemon=True
).start()

@app.route("/")
def home():
    return "ON Downloader is running!"

@app.route("/health")
def health():
    return {"status": "ok"}
    
