---
name: feature-gap
description: Every feature task ends with a delivered feature or an engine gap report. Use when implementing bot features or when engine support is missing.
---

# Feature Gap

Ровно один исход: **доставить фичу** или **явно сказать, чего нет в engine**. Не молчать и не обходить gap хрупким хаком (кроме явной просьбы).

```
Может engine это чисто?
  да → сделать (добавить generic кусок в engine, если надо)
  нет → report engine gap, стоп
```

## A — Feature summary (всегда после успеха)

**What was added** / **Why** / **Files changed** (markdown links; engine vs bot, если список длинный).

## B — Engine gap report

Начать с: **Something important is missing in our engine.**

Потом: what is missing, where in `bot_engine`, why без этого нельзя, benefits.

## Куда код

| | |
|--|--|
| `src/bot_engine` | переиспользуемое |
| `src/bots/<bot>` | domain, locales, UI |

Уже есть API в engine — не копировать. Два инстанса (два списка / два бота) — сначала база, потом инстансы.
