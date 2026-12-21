
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 ON Downloader botiga xush kelibsiz!\n\n"
        "Video havolasini yuboring.\n"
        "Qo'llab-quvvatlanadigan manbalar: "
        "YouTube va boshqa mos platformalar."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📥 Foydalanish:\n"
        "1. Video havolasini yuboring.\n"
        "2. Bot havolani tekshiradi.\n"
        "3. Mavjud imkoniyatlar haqida xabar beradi."
    )

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not url.startswith(("https://", "http://")):
        await update.message.reply_text("❌ To'g'ri havola yuboring.")
        return

    await update.message.reply_text(
        "🔎 Havola qabul qilindi!\n"
        "Yuklab olish funksiyasi keyingi bosqichda ulanadi."
    )

def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))

    app.run_polling()

if __name__ == "__main__":
    main()
  
