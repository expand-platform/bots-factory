---
name: engine
description: bot_engine extension pattern — base in engine, concrete impl in the bot. Use when adding scheduler, repositories, plugins, handlers, or shared infrastructure.
---

# Engine extension pattern

```
bot_engine/     → abstract base (API + lifecycle)
src/bots/<bot>/ → concrete implementation (domain)
```

Wire in bot `App` (`BaseApp`) from `main.py`. Engine **не** импортирует bot.

## Wiring

```python
app.set_languages(...)
app.set_database()
app.set_menu_commands()
app.set_repositories()
app.set_api(...)              # client created in main
app.set_handlers(...)
app.set_extra_settings()      # scanner, notifier, …
app.set_scheduler(app.configure_scheduler())
server.run()
```

| Кусок | Engine | Bot |
|-------|--------|-----|
| Users / cache | `Database`, `MongoDB`, `Cache` | as-is |
| Domain DB | `BaseRepository` | `ProjectsRepository`, … |
| Jobs | `BaseScheduler` | `BotScheduler` |
| App | `BaseApp` | `App` |
| HTTP | `FastAPIServer` | `BotServer` |
| JSON API | `BaseApiClient` | `FreelanceHuntApi` |
| Time | `utils/DateTimeZones` | hours from Mongo |
| HTML scrape | `BaseParser` | only if needed; freelance scan = API |

Новая абстракция: base в `bot_engine/` → hook в этом скилле → subclass в боте → wire в `App`/`main.py`. Domain-коллекции не класть в engine `MongoDB`.

## Must-know

- **TZ:** Railway = UTC. Cron/карточки/часы — `DateTimeZones.EUROPE_KYIV`. Не вычитать 3 часа.
- **Scheduler:** `add_*` до `start()` копятся, после — сразу (`replace_existing`). `reschedule_job` без `replace_existing`.
- **Два слоя БД:** engine `Database` = users/cache; bot `BaseRepository` = projects/skills/settings.
- **Handlers:** `@dataclass` FeatureHandler / NumberedListCrud; тексты в `locales/`, не `data/messages.py`.
- **Reply buttons:** match labels from **all** locales. Inline + persistent reply keyboard — не слать второе «меню» ради Back.

## Anti-patterns

- Класс `Database` в боте рядом с engine `Database`
- Copy-paste APScheduler вместо `BaseScheduler`
- Domain collections внутри engine Mongo
- Ручной `__init__` у dataclass-хендлера
