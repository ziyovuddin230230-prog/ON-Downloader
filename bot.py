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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
logger = logging.getLogger(__name__)


def valid_url(url):
    try:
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
    except Exception:
        return False


def download_video(url, folder):
    output = Path(folder) / "video.%(ext)s"

    options = {
        "format": "best[ext=mp4][height<=720]",
        "outtmpl": str(output),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "max_filesize": MAX_SIZE,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)

    files = [
        p for p in Path(folder).iterdir()
        if p.is_file() and p.suffix.lower() == ".mp4"
    ]

    if not files:
        raise FileNotFoundError("MP4 video topilmadi")

    filepath = files[0]

    if filepath.stat().st_size > MAX_SIZE:
        raise ValueError("Video hajmi 45 MB dan katta")

    return filepath, info.get("title", "ON Downloader")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 ON Downloader botiga xush kelibsiz!\n\n"
        "YouTube havolasini yuboring.\n"
        "Faqat yuklab olishga ruxsatingiz bo'lgan videolarni yuboring."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📥 ON Downloader\n\n"
        "1. YouTube havolasini yuboring.\n"
        "2. Bot havolani tekshiradi.\n"
        "3. Mos video bo'lsa, Telegram orqali yuboradi.\n\n"
        "Format: MP4, 720p gacha.\n"
        "Hajmi: 45 MB gacha."
    )


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not valid_url(url):
        await update.message.reply_text(
            "❌ Hozircha faqat HTTPS YouTube havolalari qabul qilinadi."
        )
        return

    status = await update.message.reply_text(
        "⏳ Video tekshirilmoqda..."
    )

    try:
        with tempfile.TemporaryDirectory() as folder:
            filepath, title = await asyncio.to_thread(
                download_video, url, folder
            )

            await status.edit_text("📤 Video yuborilmoqda...")

            with open(filepath, "rb") as video:
                await update.message.reply_video(
                    video=video,
                    caption=title[:900],
                    read_timeout=120,
                    write_timeout=120,
                    connect_timeout=30,
                )

    except Exception:
        logger.exception("Video processing error")
        await status.edit_text(
            "❌ Videoni yuklab bo'lmadi.\n"
            "Havola, format yoki hajmni tekshiring."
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
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_link
        )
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
    
