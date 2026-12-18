---
name: development
description: Coding conventions — file naming, folder layout, dataclasses, locales, constants. Use when creating or moving files, or deciding where new logic belongs.
---

# Development conventions

Reference: `freelance_bot`. Wiring → skill `engine`. Deliver vs gap → `feature-gap`. Python → `virtual-environment`.

## Куда код

| | |
|--|--|
| Другим ботам / второй инстанс | `src/bot_engine/` (сначала база, потом инстанс) |
| Только этот бот | `src/bots/<bot>/` |
| Engine не импортирует bot | |

Не копировать `CategoriesHandler` → `KeywordsHandler`. Новый список = инстанс базы.

## Naming

PascalCase файл = главный класс (`ScanManager.py`). snake_case только `main.py`, `locales/ru.py`. Import path = регистр файла (Linux CI). Один главный класс на файл.

Логика в **`@dataclass`**, не свободные функции и не ручной `__init__`. Исключения: `main.py`, locales, `StatesGroup`.

## Layout (`freelance_bot/`)

| Папка | Что |
|-------|-----|
| `app/App.py`, `main.py` | composition root |
| `bot/states/` | `StatesGroup` на фичу, не один `BotStates` |
| `config/` | `BotConfig`, Commands, Messages, Buttons |
| `handlers/` | `AdminHandlers` + `settings/`, `keyboards/`, `validators/` |
| `locales/` | весь user-facing текст |
| `models/` | DTO + Mongo field names |
| `database/` | `BaseRepository` subclasses |
| `projects/` | picker, notifier, formatter |
| `filters/` | domain filters (не Telegram AccessLevel) |
| `scanner/` | `ScanManager` → `Scanner` |
| `scheduler/` | `BotScheduler` |

Scanner не знает scheduler/часы. Notifier не пишет в БД. Handlers не зовут API напрямую.

## Locales & constants

Тексты только в `locales/`. Ключи — `BotMessages` / `BotButtons`. Связанные константы — `frozen` dataclass + singleton, не `UPPER_CASE` в handler.

`_send_message`: locale value = `list[str]`; flatten `a + b`, не `[list, list]`.

## Anti-patterns

| ❌ | ✅ |
|----|-----|
| Всё в `AdminHandlers.py` | модуль на фичу |
| `data/messages.py` | `locales/` |
| `self.x = x` в `__init__` | поле dataclass |
| snake_case файл с классом | `ScanManager.py` |
| Bot-код в engine | `src/bots/<bot>/` |
| Файл > ~300 строк, смесь I/O + domain | новый модуль или спроси куда |
