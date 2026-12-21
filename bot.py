import os
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL")
PORT = int(os.getenv("PORT", "10000"))

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 ON Downloader botiga xush kelibsiz!\n\n"
        "Video havolasini yuboring.\n"
        "Yuklab olish funksiyasi keyingi bosqichda ulanadi."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📥 Foydalanish:\n"
        "1. Video havolasini yuboring.\n"
        "2. Bot havolani qabul qiladi.\n"
        "3. Yuklab olish imkoniyati keyingi bosqichda qo‘shiladi."
    )


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not url.startswith(("https://", "http://")):
        await update.message.reply_text("❌ Iltimos, to‘g‘ri havola yuboring.")
        return

    await update.message.reply_text(
        "🔎 Havola qabul qilindi!\n"
        "Yuklab olish funksiyasi hali ulanmagan."
    )


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    if not WEBHOOK_SECRET:
        raise ValueError("WEBHOOK_SECRET sozlanmagan!")

    if not RENDER_URL:
        raise ValueError("RENDER_EXTERNAL_URL topilmadi!")

    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link)
    )

    application.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path="telegram",
        webhook_url=RENDER_URL.rstrip("/") + "/",
        secret_token=WEBHOOK_SECRET,
    )


if __name__ == "__main__":
    main()
    
