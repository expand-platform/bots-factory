---
name: todo
description: Per-project roadmap. Use when implementing features, planning, or checking done vs planned for a bot.
---

# Todo

| Bot | Status |
|-----|--------|
| `sport_home_bot` | Done |
| `school_bot` | Done |
| `freelance_bot` | **Done M2** — live; **M3** HITL GPT (не full-auto) |

**Principle:** один milestone за раз. Не делать «идеальный бот».

---

## Freelance_bot

Пофиксить баг 2026-08-30 14:42:42,360 (__init__.py:10441 WorkerThread1) ERROR - TeleBot: "A request to the Telegram API was unsuccessful. Error code: 400. Description: Bad Request: message is too long"

Это когда проект, который в /parse, скорее всего, слишком длинный или какой-то непонятный знак попадается

Код: `src/bots/freelance_bot/`. Engine-first. Поведение — Mongo через бота; `.env` только секреты.

**Сейчас:** M2 закрыт, production на Railway. M3 задан, не начат. Бот **не откликается** сам. Scorer — stage 2 M3, не сразу.

### Канон имён

| Роль | Класс |
|------|--------|
| Интервал | `BotScheduler` (engine `BaseScheduler`) |
| Вход job / `/scan` | `ScanManager` → рабочие часы → `Scanner` (проекты, `is_remote_job=False`). Было `/parse` |
| Вход вакансий / `/work` | тот же скан, `is_remote_job=True`; докрутка на следующих итерациях |
| Лента | `FreelanceHuntApi` (`GET /v2/projects`); HTML parser не в цикле |
| Отбор | `ProjectPicker`: `CategoryFilter` → `BidCountFilter` → `ProjectFlagsFilter` → TitleFilter (флаг) |
| Флаги | `is_remote_job=False` = только проекты (API `false`); режем True / premium / personal |
| Telegram | `TelegramNotifier` |
| Dedup | `ProjectsRepository.mark_seen` только после notify |

```
BotScheduler ──interval──► ScanManager ──hours──► Scanner
  API pages (сегодня Kyiv, cap MAX_PAGES_TO_SCAN=10)
  → pick → notify → mark_seen
```

Watch-навыки — коллекция `skills` (`is_watched`), не `settings.categories`. Пустой watch = не notify.

### Roadmap

| # | Milestone | Status |
|---|-----------|--------|
| M0 Foundation | scheduler, keywords, notify | Done |
| M1 Notify | фильтр → Telegram | Done |
| M2 Deploy | Railway + leftover | **Done** |
| M3 AI proposals | GPT HITL: `/scan` + `/work`; resume/GitHub/ToV | Defined |
| M4 Dataset | проект + отклик + `won` | Long-term |

### M2 — Done

Railway project `freelance-bot`, internal Mongo → `DATABASE_TOKEN`, env production, smoke `/start` + `/parse`. Bind `0.0.0.0:$PORT` + `/health`, `railway.toml`, filters, jobs, today-cutoff, daily cleanup 22:00 Kyiv, `/today`. Деплой: `make up-freelance`. Python pin: `.python-version` `3.13.15` (mise attestations).

Локальный Mongo из `.env` не трогать.

### Настройки

Mongo: `poll_interval_minutes` (дефолт 60), часы 07–19 Пн–Пт `Europe/Kyiv`, `max_bid_count=35`, `is_remote_job=False`, `skip_premium/personal=True`, `scan_enabled`, `keywords` (TitleFilter выключен).

Env: `BOT_TOKEN`, `DATABASE_*`, `SUPER_ADMIN_ID`, `ADMIN_IDS`, `FH_API_TOKEN`.

Команды: `/start`, `/parse`, `/today`, `/settings`, `/categories`, `/scheduled`, `/clean`. M3: `/parse` → `/scan`; `/work`.

### M3 — AI proposals (HITL-тест)

Не full-auto. Цель — проверить, как GPT откликается **с нашим согласованием**. Если тексты ок — потом фулл-контроль (сабмит без кнопки). Это уже после M3.

Писатель знает **полный** контекст (Mongo / файлы, не `.env`): резюме, опыт, портфолио, GitHub. Tone of voice — **имитация моего**, с примеров и правок, не «пиши профессионально».

Поверхности: (1) фриланс-проекты `/scan` (`is_remote_job=False`; было `/parse`), (2) вакансии `/work` (`is_remote_job=True`, FH). В перспективе тот же контур помогает искать **долгосрочную работу**. Stage 1 — HITL на `/scan`; `/work` докручиваем на следующих итерациях (тот же Scanner/Picker, инверсия флага).

**Stage 1 (этот milestone)**
- Команда: `/parse` → `/scan` (локали, меню, хендлер).
- `ProposalWriter` (GPT) пишет текст отклика.
- Контекст: резюме + опыт + портфолио + GitHub (широкий и глубокий).
- ToV: имитация, учимся на примерах и правках.
- Черновик на **все** FH-проекты, что прошли M1/M2 фильтры (watch, flags, bids).
- Карточка в Telegram + текст → approve / reject / edit. Apply **только** после ok.
- Сохранить `proposal_text` + решение (для ToV и M4).

**Stage 2 (после того как тексты ок)**
- Scoring: не писать на все подряд, выбирать более достойные.
- TitleFilter / DescriptionFilter / scorer — сюда, не в stage 1.

**Следующие итерации / перспектива (тот же M3-контур)**
- `/work` — поиск вакансий, `is_remote_job=True` (не офис, не «только проекты»).
- HITL-отклик на вакансии тем же GPT + контекст + ToV.
- Долгосрок / постоянная работа — когда `/work` живой и HITL на `/scan` уже ок.

**Не в M3:** автосабмит без кнопки, win-модель, inner-card HTML, веб-UI, E2E.

### M4 (не сейчас)

Копить `projects` + `won`; inner-card scrape не в notify-цикле. Win-модель — после лейблов.

## School_bot

1. Make an approve for new users

Each new user get access_level = "guest". When the user is started my bot, the bot sends me request to approve or reject the user. 

The chain is:
1. /start
2. bot -> send message with inline keyboard buttons "Approve" or "Reject" and the name / username of the user ({name} / @{username} wants to join the bot, what do you want to do?)
3. Approve button changes access_level to "user" and sends message "User {name} / @{username} approved". It also notifies the user about the approval -> "You are approved! Welcome to the bot!"
4. Reject button keeps access_level as "guest" and sends message "User {name} / @{username} rejected". It doesn't notify the user.