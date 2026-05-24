# DataFlywheel

> Send a YouTube URL from your phone via Telegram → a distilled Markdown report lands on **your own computer**, never touching a third-party SaaS.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Self-hosted](https://img.shields.io/badge/runs-100%25%20local-green.svg)]()
[![Status: production-grade PoC](https://img.shields.io/badge/status-production--grade%20PoC-orange.svg)]()

```
phone (Telegram)  ──URL──►  bot (on your PC)  ──audio──►  Gemini API  ──text──►  ~/Documents/DataFlywheel/*.md
                                                                                  (stays on your disk)
```

## What it is

A ~200-line single-file Python script that:

1. Listens on **your own** Telegram bot for YouTube URLs
2. Downloads the audio locally with `yt-dlp` + `ffmpeg`
3. Distills it via **Gemini 2.5 Flash** native audio understanding
4. Saves a structured Markdown report (`TL;DR / Key Points / Detailed Notes / Quotes / Action Items`) to a folder on **your disk**
5. Deletes the audio file from Google's side immediately after distillation

No queue server, no cloud storage, no SaaS in the middle. The only outbound network calls are to YouTube (audio download) and Google AI Studio (audio → text). That's it.

## Why this exists (the 30-second pitch)

**Anthropic's 2026-06-15 data-retention policy change** is forcing people to rethink "free notebooking AI". DataFlywheel is the opposite design:

- **Your data stays on your computer.** URL, audio, Markdown — all local. No vendor lock on your reading queue.
- **Hedge by design.** Default backend is Gemini (free tier). The audio→text adapter is one function — swap for Claude / Whisper / local model in ~20 lines.
- **No subscription, no account, no $10/mo.** Bring your own Gemini key (free), run on your own machine, archive forever.

If you currently paste URLs into ChatGPT / Claude / Notion AI just to read them later — this is what that workflow looks like when **you own it**.

## Quickstart (5 minutes)

```bash
# 1. Clone & install
git clone https://github.com/<your-handle>/dataflywheel.git
cd dataflywheel
pip install -r requirements.txt

# 2. Install ffmpeg (yt-dlp needs it)
#    Windows: https://www.gyan.dev/ffmpeg/builds/ → unzip → add bin/ to PATH
#    macOS:   brew install ffmpeg
#    Linux:   sudo apt install ffmpeg

# 3. Get two free keys
#    TG_BOT_TOKEN  → Telegram @BotFather → /newbot → copy token
#    GOOGLE_API_KEY → https://aistudio.google.com/apikey → "Create API key"

# 4. Configure
cp .env.example .env
# edit .env, paste the two tokens

# 5. Run
python main.py
# you should see:  [OK] DataFlywheel client PoC running. Output -> ~/Documents/DataFlywheel
```

Now open Telegram on your phone, DM your bot, paste any YouTube URL. ~30-90 seconds later the bot replies with the path to a Markdown file on your computer.

## What you get (example output)

```markdown
---
video_id: dQw4w9WgXcQ
title: Example talk on distributed systems
channel: SomeConf
duration_sec: 2715
url: https://youtube.com/watch?v=...
distilled_at: 2026-05-24T03:14:00
model: gemini-2.5-flash
---

## TL;DR
Three-sentence summary of the talk's core argument.

## Key Points
- 5–10 bullet points, each one or two sentences.
- Captures the load-bearing ideas, not filler.

## Detailed Notes
Timeline-ordered notes with data, names, events, and quoted claims.

## Quotes
> "Memorable verbatim line." — 03:42
> ...

## Action Items
- If the video implies any concrete next step, it lands here.
```

## Architecture (the whole thing)

```
┌──────────────────────────────────────────────────────────────────┐
│  YOUR COMPUTER (everything below this line stays here)           │
│                                                                  │
│  python-telegram-bot  ──┐                                        │
│         │                │                                       │
│         ▼                │                                       │
│  is_youtube_url()        │                                       │
│         │                │                                       │
│         ▼                │                                       │
│  yt-dlp  ──►  /tmp/<id>.mp3                                      │
│         │                                                        │
│         ▼                                                        │
│  ┌────────────────────────────────────────────────────────┐      │
│  │  ONLY outbound call: Gemini API (audio upload + text)  │ ───► Google
│  │  → genai.upload_file → generate_content → delete_file  │      │
│  └────────────────────────────────────────────────────────┘      │
│         │                                                        │
│         ▼                                                        │
│  ~/Documents/DataFlywheel/<videoID>_<timestamp>.md               │
└──────────────────────────────────────────────────────────────────┘
```

One file (`main.py`, ~200 lines), one config (`.env`), one output folder. No daemon, no database, no auth layer, no cloud function. If something breaks you can read the whole codebase in 10 minutes.

## Comparison to alternatives

| | DataFlywheel | OpenAI Distillation API | NVIDIA NeMo / NeMo-Curator | SaaS "summarize YouTube" tools |
|---|---|---|---|---|
| Data leaves your machine? | only to Gemini API (with your key) | yes, OpenAI cloud | depends (mostly self-host) | yes, vendor cloud |
| Per-user subscription | none (BYOK Gemini free tier) | usage-based + retention | none (self-host) | $5–$15 / month |
| Code surface to audit | ~200 lines, single file | closed | thousands of files | closed |
| Mobile trigger | Telegram bot built-in | none | none | sometimes |
| 6/15 Anthropic retention hedge | yes (no Anthropic dep) | irrelevant | yes | varies |
| Production hardness | PoC-grade but daily-driven | enterprise | enterprise | enterprise |

DataFlywheel does **less** than the enterprise options on purpose. It's a *user-owned* tool, not a platform.

## Why "DataFlywheel" — the long pitch

The original concept was a continuous distill loop: every video you watch becomes a Markdown note, every Markdown note feeds your second brain, your second brain trains better prompts, better prompts produce sharper notes — a flywheel of *your own data, on your own disk, that no vendor can take away or change retention policy on*.

Anthropic's June 15, 2026 policy change (opt-out from training-data use becomes harder, retention defaults shift) sharpened that intuition. The cheap way to hedge is to make your reading pipeline depend on **no single vendor**. Swap audio backends in 20 lines. Swap the LLM in 30. The Markdown stays.

## Roadmap (in priority order)

- [ ] `--backend whisper-local` — fully offline mode (Gemini becomes optional)
- [ ] `--backend claude` — Anthropic adapter for users who already pay
- [ ] tagging / per-channel routing — `#deep` goes to one folder, `#news` to another
- [ ] obsidian / logseq sync helper
- [ ] CLI mode (no Telegram, just `dataflywheel <url>`)

If you want one of these — open an issue, or send a PR. This is a tiny codebase; one good evening gets a feature in.

## Contributing

PRs welcome. Keep the philosophy:

1. **Single file stays single file.** Don't introduce a package layout to add 2 features.
2. **No new outbound calls without a flag.** If your feature uploads anything new, it's opt-in.
3. **Markdown is the lingua franca.** Don't add a SQLite-only output mode.
4. **No telemetry. Ever.**

## License

[MIT](LICENSE). Use it commercially, fork it, white-label it, ship it as part of your product. No restrictions, no attribution required (but a star helps).

## Honest disclosure

- Author runs this daily; it is *not* a weekend toy.
- It is also *not* a polished product. The error handling is minimal. The Telegram bot has no auth (anyone who knows your bot's username can send it URLs — keep the username unguessable, or add a chat-id allowlist in `handle_message`).
- Distilled quality is whatever Gemini 2.5 Flash gives you. For dense technical talks, expect to re-listen to ~10% of segments. For interview-style content, it's usually right.
- The 2026-05-21 Gemini 3.5 Flash pricing hike narrowed the cost-arbitrage gap vs Claude Haiku 4.5. Free tier still covers the personal use case; check `aistudio.google.com/apikey` quotas before scaling.

If any of that disqualifies it for your use case — totally fair. The README is here to tell you the truth, not to sell you.
