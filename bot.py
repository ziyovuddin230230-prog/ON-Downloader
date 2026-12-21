import os
import logging
import asyncio
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp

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

MAX_SIZE = 45 * 1024 * 1024

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 ON Downloader botiga xush kelibsiz!\n\n"
        "Video havolasini yuboring."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📥 ON Downloader\n\n"
        "Havolani yuboring.\n"
        "Bot mavjud imkoniyatlarni tekshiradi."
    )


def validate_url(url):
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()

    return (
        parsed.scheme == "https"
        and (
            host == "youtube.com"
            or host.endswith(".youtube.com")
            or host == "youtu.be"
        )
    )


def download_video(url, folder):
    options = {
        "format": "best[ext=mp4][height<=720]",
        "outtmpl": str(Path(folder) / "%(id)s.%(ext)s"),
        "max_filesize": MAX_SIZE,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 20,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        filepath = Path(ydl.prepare_filename(info))

    if not filepath.exists():
        raise FileNotFoundError("Video topilmadi")

    if filepath.stat().st_size > MAX_SIZE:
        raise ValueError("Fayl hajmi katta")

    return filepath, info.get("title", "ON Downloader")


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not validate_url(url):
        await update.message.reply_text(
            "❌ Hozircha faqat HTTPS YouTube havolalari qabul qilinadi."
        )
        return

    await update.message.reply_text("⏳ Havola tekshirilmoqda...")

    try:
        with tempfile.TemporaryDirectory() as folder:
            filepath, title = await asyncio.to_thread(
                download_video, url, folder
            )

            await update.message.reply_text("📤 Fayl yuborilmoqda...")

            with open(filepath, "rb") as video:
                await update.message.reply_video(
                    video=video,
                    caption=title[:900],
                    read_timeout=120,
                    write_timeout=120,
                    connect_timeout=30,
                )

    except Exception:
        logger.exception("Download error")
        await update.message.reply_text(
            "❌ Videoni qayta ishlash amalga oshmadi. "
            "Boshqa ruxsat etilgan havolani tekshiring."
        )


def main():
    if not TOKEN or not WEBHOOK_SECRET or not RENDER_URL:
        raise ValueError("Render Environment Variables tekshiring!")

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
        webhook_url=RENDER_URL.rstrip("/") + "/telegram",
        secret_token=WEBHOOK_SECRET,
    )


if __name__ == "__main__":
    main()
    
