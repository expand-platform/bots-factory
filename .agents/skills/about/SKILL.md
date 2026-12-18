---
name: about
description: Bots-factory monorepo layout, maintained bots, shared engine. Use when onboarding or deciding where code should live.
---

# About

Monorepo Telegram-ботов. Общий engine: `src/bot_engine` (pyTelegramBotAPI + MongoDB).

| Bot | Path | Status |
|-----|------|--------|
| `freelance_bot` | `src/bots/freelance_bot` | Done (M2, Railway) |
| `school_bot` | `src/bots/school_bot` | Done |
| `sport_home_bot` | `src/bots/sport_home_bot` | Done |

Другие папки под `src/bots/` — legacy. Секреты в `.env`; какой бот — `ACTIVE_BOT`. Конвенции — skill `development`, wiring — `engine`.
