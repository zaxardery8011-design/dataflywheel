# Changelog

All notable changes to DataFlywheel are documented here.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] — 2026-05-24

### Added
- Initial public release.
- Single-file Python pipeline: Telegram bot -> `yt-dlp` audio download -> Gemini 2.5 Flash native-audio distill -> Markdown report on local disk.
- Structured five-section output schema (`TL;DR` / `Key Points` / `Detailed Notes` / `Quotes` / `Action Items`).
- BYOK Gemini (free tier supported); BYOT Telegram bot token.
- `DISTILL_LANG` env var: `en` (default) or `zh` for Traditional Chinese prompt.
- MIT license.
