"""DataFlywheel: Telegram bot -> YouTube URL -> Gemini audio distill -> local Markdown.

Single-file standalone. Data stays on this machine; the only outbound traffic is
the Gemini API call for the audio file (uploaded, distilled, then deleted).
"""

import os
import re
import sys
import time
import asyncio
import logging
import tempfile
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
import yt_dlp
import google.generativeai as genai
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters


YOUTUBE_RE = re.compile(
    r"(?:https?://)?(?:www\.|m\.)?(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)[\w-]+",
    re.IGNORECASE,
)

DISTILL_PROMPT_EN = """Distill this YouTube video's audio into a structured Markdown report.

Video title: {title}
Duration: {duration} seconds
Channel: {channel}

Output the following sections, in this exact order, in Markdown:

## TL;DR
Two or three sentences capturing the core argument.

## Key Points
5-10 bullets, each one or two sentences. Load-bearing ideas only.

## Detailed Notes
Timeline-ordered notes with concrete data, names, events, and quoted claims.

## Quotes
3-5 verbatim quotes with approximate timestamps (mm:ss).

## Action Items
Concrete next steps implied by the video, as bullets. Write "None" if there are none.
"""

DISTILL_PROMPT_ZH = """請對這段 YouTube 影片音訊做專業蒸餾摘要，輸出 markdown 格式。

影片標題：{title}
影片時長：{duration} 秒
頻道：{channel}

請依下列章節輸出（全文繁體中文）：

## TL;DR
2-3 句話總結核心觀點。

## Key Points
5-10 條重點，每條 1-2 句。

## Detailed Notes
依時間序列出影片內容的詳細筆記，含關鍵數據、人名、事件、引用。

## Quotes
節錄 3-5 條原文引述，標註大致 timestamp（mm:ss）。

## Action Items
如果有可執行行動，列 bullet；沒有就寫「無」。
"""


def load_env():
    load_dotenv()
    tg = os.environ.get("TG_BOT_TOKEN")
    gk = os.environ.get("GOOGLE_API_KEY")
    out = os.environ.get("OUTPUT_DIR") or str(Path.home() / "Documents" / "DataFlywheel")
    lang = (os.environ.get("DISTILL_LANG") or "en").lower()
    if not tg:
        sys.exit("[FATAL] TG_BOT_TOKEN not set in .env")
    if not gk:
        sys.exit("[FATAL] GOOGLE_API_KEY not set in .env")
    out_path = Path(out)
    out_path.mkdir(parents=True, exist_ok=True)
    return tg, gk, out_path, lang


def is_youtube_url(text: str) -> bool:
    if not text:
        return False
    return bool(YOUTUBE_RE.search(text))


def download_audio(url: str, tmp_dir: str):
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(tmp_dir, "%(id)s.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "128",
        }],
        "quiet": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
    audio_path = os.path.join(tmp_dir, f"{info['id']}.mp3")
    meta = {
        "id": info.get("id", "unknown"),
        "title": info.get("title", "Untitled"),
        "channel": info.get("uploader", "Unknown"),
        "duration": info.get("duration", 0),
        "url": url,
    }
    return audio_path, meta


def distill_with_gemini(audio_path: str, meta: dict, api_key: str, lang: str = "en") -> str:
    genai.configure(api_key=api_key)
    audio_file = genai.upload_file(path=audio_path, mime_type="audio/mpeg")
    while audio_file.state.name == "PROCESSING":
        time.sleep(2)
        audio_file = genai.get_file(audio_file.name)
    if audio_file.state.name != "ACTIVE":
        raise RuntimeError(f"Gemini file upload failed: state={audio_file.state.name}")
    model = genai.GenerativeModel("gemini-2.5-flash")
    template = DISTILL_PROMPT_ZH if lang in ("zh", "zh-tw", "zh-cn") else DISTILL_PROMPT_EN
    prompt = template.format(
        title=meta["title"],
        duration=meta["duration"],
        channel=meta["channel"],
    )
    response = model.generate_content([prompt, audio_file])
    genai.delete_file(audio_file.name)
    return response.text


def save_markdown(meta: dict, distilled: str, output_dir: Path) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_id = re.sub(r"[^\w-]", "_", meta["id"])
    fpath = output_dir / f"{safe_id}_{ts}.md"
    header = (
        f"---\n"
        f"video_id: {meta['id']}\n"
        f"title: {meta['title']}\n"
        f"channel: {meta['channel']}\n"
        f"duration_sec: {meta['duration']}\n"
        f"url: {meta['url']}\n"
        f"distilled_at: {datetime.now().isoformat()}\n"
        f"model: gemini-2.5-flash\n"
        f"---\n\n"
        f"# {meta['title']}\n\n"
    )
    fpath.write_text(header + distilled, encoding="utf-8")
    return fpath


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text:
        return
    text = msg.text.strip()
    if not is_youtube_url(text):
        await msg.reply_text("Please send a YouTube URL.")
        return

    api_key = context.bot_data["google_api_key"]
    output_dir = context.bot_data["output_dir"]
    lang = context.bot_data["distill_lang"]
    loop = asyncio.get_running_loop()

    status = await msg.reply_text("URL received. Downloading audio...")
    with tempfile.TemporaryDirectory() as tmp:
        audio_path, meta = await loop.run_in_executor(
            None, download_audio, text, tmp
        )
        await status.edit_text(
            f"Downloaded ({meta['title'][:60]}). Distilling with Gemini..."
        )
        distilled = await loop.run_in_executor(
            None, distill_with_gemini, audio_path, meta, api_key, lang
        )
        out_file = await loop.run_in_executor(
            None, save_markdown, meta, distilled, output_dir
        )
    await status.edit_text(f"Done. Markdown saved to: {out_file}")


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    tg_token, google_key, output_dir, lang = load_env()
    app = Application.builder().token(tg_token).build()
    app.bot_data["google_api_key"] = google_key
    app.bot_data["output_dir"] = output_dir
    app.bot_data["distill_lang"] = lang
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print(f"[OK] DataFlywheel running. Output -> {output_dir}  (lang={lang})")
    print("[OK] Send a YouTube URL to your TG bot to start distillation.")
    app.run_polling()


if __name__ == "__main__":
    main()
