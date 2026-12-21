

import os
import asyncio
import threading
from flask import Flask
from telegram.ext import Application

app = Flask(__name__)

async def run_bot():
    application = (
        Application.builder()
        .token(os.environ["BOT_TOKEN"])
        .build()
    )

    from bot import start, help_command, handle_link
    from telegram.ext import CommandHandler, MessageHandler, filters

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link)
    )

    await application.initialize()
    await application.start()
    await application.updater.start_polling()

    await asyncio.Event().wait()

def start_bot():
    asyncio.run(run_bot())

threading.Thread(target=start_bot, daemon=True).start()

@app.route("/")
def home():
    return "ON Downloader is running!"

@app.route("/health")
def health():
    return {"status": "ok"}
