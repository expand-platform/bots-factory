# School bot — removed legacy code

What was deleted on 2026-07-28 and why. The bot now runs on `bot_engine` handlers + MongoDB via `main.py`. Git history keeps the old files if you need to recover them.

## Removed folders

### `dialogs/`

Old dialog system before `CommonHandlers` / `AdminHandlers`.

| File | What it did |
|------|-------------|
| `DialogGenerator.py` | Generic dialog builder: slash commands, states, DB callbacks |
| `UserDialogs.py` | Student commands: `/start`, `/schedule`, `/hometask`, `/payment`, `/lessons`, `/version` |
| `AdminDialogs.py` | Admin flows: `/nv`, `/uu`, bulk editor, income stats, monthly refresh |
| `BotDialogs.py` | Wired UserDialogs + AdminDialogs at startup |
| `InlineKeyboard.py` | Legacy keyboard helper for dialogs |
| `data/commands_list.py` | Telegram menu for old system (`/hometask`, `/done`, etc.) |
| `data/replies.py` | Static reply templates |

**Revive if:** you want to copy an old multi-step flow verbatim instead of reimplementing it with `SlashCommands` + `BotStates`.

---

### `database/` (school_bot local)

Parallel DB layer — **not** `bot_engine.database.Database`.

| File | What it did |
|------|-------------|
| `Database.py` | Singleton Cache + MongoDB sync, guest creation, `update_user` |
| `MongoDB.py` | Direct pymongo: users, schedule, versions, replicas |
| `Cache.py` | In-memory user cache for legacy bot |

**Revive if:** you run old `dialogs/` or `bot/Bot.py` without migrating to engine DB.

---

### `bot/`

Legacy Telegram bot wrapper.

| File | What it did |
|------|-------------|
| `Bot.py` | Own TeleBot instance + Cache + admin notify |
| `Filters.py` | Access level filter via legacy Database |
| `States.py` | Old FSM groups (`VersionSequenceStates`, `BulkEditorStates`, …) |

**Revive if:** restoring dialog generator state machines. Active code uses `bot_engine.data.States.BotStates`.

---

### `utils/`

| File | What it did |
|------|-------------|
| `Time.py` | APScheduler: weekly Mongo replica (legacy Bot + MongoDB) |
| `Logger.py` | Print logger |
| `Dotenv.py` | Duplicate of `bot_engine.utils.Dotenv` |
| `Json.py`, `Path.py` | Unused helpers |

**Revive if:** you want legacy weekly backup without engine `Scheduler`. Engine scheduler still has `make_weekly_backup` (not auto-started from `main.py`).

---

### `data/schedule_days.py`

Weekday names for schedule collection seeding. Active schedule uses `bot_engine.plugins.datetime.SchedulerHelpers.SCHEDULE_DAYS`.

---

## Removed user seeding

| File | What it did |
|------|-------------|
| `users/NewUser.py` | Factory for guest/admin/student dicts |
| `users/InitialUsers.py` | Loaded `INITIAL_USERS`, pinned admin IDs |
| `users/initial_users_list.py` | Hardcoded student list (was fully commented) |

**Revive if:** you need a script to bulk-seed Mongo from a Python list. Today users live in MongoDB and are loaded via `Database.cache_users()`.

---

## Refactored (kept, cleaned)

| File | Change |
|------|--------|
| `handlers/BotHandlers.py` | Removed Binance/platform_bot imports; extends engine `Handlers` |
| `handlers/GuestHandlers.py`, `UserHandlers.py` | Removed platform_bot stubs; empty placeholders for future |
| `plugins/BotPlugins.py` | Fixed import: was `platform_bot.handlers.BotHandlers` |
| `main.py` | Removed unused `bot_handlers`, duplicate `Scheduler` instance |
| `locales/ru.py` | Removed ~40 lines of commented legacy message keys |
| `users/types.py` | Kept `StudentScheme` / `UserScheme` (used by engine); removed dead comments |

---

## Still in repo (not touched)

- `src/bot_engine/unused/dialogs/` — old engine dialog templates
- `src/bot_engine/unused/templates/` — old DialogGenerator copies

---

## Active architecture (after cleanup)

```
main.py
  → bot_engine: Bot, Database, Languages, Scheduler (inside Handlers)
  → handlers: CommonHandlers, AdminHandlers (+ AdminHandlerHelpers)
  → config, locales, users/types.py
```

If something from the table above is needed again, say which feature — easier to re-wire through engine than to restore the whole legacy stack.
