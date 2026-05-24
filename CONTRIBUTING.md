# Contributing to DataFlywheel

Thanks for considering a contribution. Read this first — it's short.

## What this project is

DataFlywheel is a ~200-line single-file Python script that turns YouTube URLs (sent via Telegram) into Markdown reports on your own computer. The codebase is deliberately small so that any user can read the entire surface area in 10 minutes.

The defining property is **single readable file**. Every PR is evaluated against whether it preserves that property.

## What PRs we'll happily merge

- **Bug fixes.** With a reproduction and an environment description.
- **New LLM backend adapters** (Claude, local Whisper + Llama, etc.) — as long as the adapter is opt-in via env var / flag and the default behavior is unchanged.
- **New transport adapters** (Discord bot, Signal bot, email, plain CLI) — same opt-in rule.
- **Doc improvements.** Especially "this didn't work on my OS, here's the fix" entries.
- **Tests** for the URL-parsing regex or other pure logic.

## What PRs we won't merge (please don't waste your time)

- **Anything that adds telemetry.** Including "opt-in usage analytics". No.
- **Anything that introduces a hosted / SaaS version of the project.** That's antithetical to the design.
- **Refactors that split `main.py` into a multi-file package** without a specific feature need. "It's cleaner" is not a reason; "I need to add 200 lines and they belong somewhere" might be.
- **`requirements.txt` additions** unless absolutely necessary. Each new dep is a new audit surface and a new install failure mode.
- **"Framework" abstractions** (plugin systems, hook points, config DSLs). YAGNI.
- **Breaking changes to the Markdown output schema** without a CHANGELOG entry and a version bump.

## Code style

- `ruff` and `black` defaults. No bike-shedding.
- Type hints are nice but not required.
- Comments only for non-obvious *why* (not what the code does).

## Before opening a PR

1. Run `python -c "import main"` — confirms no syntax / import errors.
2. If you touched the regex or output schema, add or update tests in `tests/`.
3. Update `README.md` if the user-facing behavior changes.
4. Add a `CHANGELOG.md` entry under `[Unreleased]`.

## Conversational PRs

If you're not sure whether your idea fits, open an Issue first labeled `discussion`. We'd rather talk for 10 minutes than reject a 4-hour PR.

## License

By contributing, you agree your contributions are MIT licensed (matching the project). No CLA, no contributor agreement.

## Code of Conduct

Be decent. Disagreements are fine; condescension and personal attacks aren't. The maintainer will close threads that turn ugly.
