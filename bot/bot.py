import logging
import os
import tempfile

import httpx
from django.conf import settings
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters, CommandHandler

logger = logging.getLogger(__name__)

BOT_TOKEN = getattr(settings, "TELEGRAM_BOT_TOKEN", "")
FMA_API_KEY = getattr(settings, "FMA_API_KEY", "")

FMA_API_BASE = "https://api.freemusicarchive.org"
ZAYCEV_SEARCH_URL = "https://zaycev.net/search.html"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Пришли мне название песни, и я найду её и скину аудиофайл."
    )


async def _send_audio(update, file_path, caption):
    with open(file_path, "rb") as audio_file:
        await update.message.reply_audio(audio_file, caption=caption)


async def _download_and_send(update, url, caption, tmp_dir):
    filename = os.path.join(tmp_dir, "track.mp3")
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.get(url, follow_redirects=True)
        resp.raise_for_status()
        with open(filename, "wb") as f:
            f.write(resp.content)
    await _send_audio(update, filename, caption)
    return filename


async def _search_fma(query):
    if not FMA_API_KEY:
        return None
    params = {"api_key": FMA_API_KEY, "query": query, "limit": 5}
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(f"{FMA_API_BASE}/api/search/tracks.json", params=params)
        resp.raise_for_status()
        data = resp.json()
    tracks = data.get("data", [])
    if not tracks:
        return None
    track = tracks[0]
    title = track.get("track_title", "песня")
    artist = track.get("artist_name", "")
    track_url = track.get("track_url")
    if not track_url:
        return None
    caption = f"{artist} — {title}" if artist else title
    return track_url, caption


async def _search_zaycev(query):
    params = {"query": query}
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    async with httpx.AsyncClient(timeout=30, headers=headers) as client:
        resp = await client.get(ZAYCEV_SEARCH_URL, params=params)
        resp.raise_for_status()
        html = resp.text

    import re

    song_links = re.findall(r'href="([^"]*/song/[^"]+)"', html)
    if not song_links:
        return None

    song_url = song_links[0]
    if song_url.startswith("/"):
        song_url = "https://zaycev.net" + song_url

    async with httpx.AsyncClient(timeout=30, headers=headers) as client:
        resp = await client.get(song_url)
        resp.raise_for_status()
        page_html = resp.text

    download_links = re.findall(
        r'href="([^"]*\.mp3[^"]*)"', page_html
    ) + re.findall(r'href="([^"]*download[^"]*)"', page_html)
    if not download_links:
        return None

    download_url = download_links[0]
    if download_url.startswith("/"):
        download_url = "https://zaycev.net" + download_url

    title_match = re.search(r"<title>([^<]+)</title>", page_html)
    title = title_match.group(1).strip() if title_match else "песня"
    caption = title

    return download_url, caption


async def search_and_send_song(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.message.text.strip()
    if not query:
        await update.message.reply_text("Напиши название песни.")
        return

    await update.message.reply_text(f"Ищу песню: {query}...")

    tmp_dir = tempfile.mkdtemp()

    try:
        result = await _search_zaycev(query)
        source = "Zaycev"

        if not result:
            result = await _search_fma(query)
            source = "FMA"

        if not result:
            await update.message.reply_text("Песня не найдена. Попробуй другое название.")
            return

        audio_url, caption = result
        await _download_and_send(update, audio_url, caption, tmp_dir)

    except Exception as e:
        logger.error("Error searching/sending song: %s", e)
        await update.message.reply_text(
            "Произошла ошибка при поиске или отправке песни. Попробуй позже."
        )
    finally:
        for f in os.listdir(tmp_dir):
            try:
                os.remove(os.path.join(tmp_dir, f))
            except OSError:
                pass
        try:
            os.rmdir(tmp_dir)
        except OSError:
            pass


def build_application():
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_and_send_song))
    return application


def run_polling():
    application = build_application()
    application.run_polling(allowed_updates=Update.ALL_TYPES)
