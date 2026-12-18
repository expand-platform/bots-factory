---
name: learn-from-mistakes
description: Log agent mistakes in MISTAKES.md; read it before similar work. Use when implementing, debugging, locales/_send_message, or after an agent-caused bug.
---

# Learning from Mistakes

Одна ошибка = одна строка в [`MISTAKES.md`](MISTAKES.md).

**До работы** в той же зоне — прочитай таблицу, примени строки с подходящими tags.  
**После бага, который ты внёс** — допиши строку в том же ходе, не откладывай.

Логировать: runtime/wrong output от твоего изменения; угадал API shape; повторил уже описанный фейл; пользователь поймал регресс после правки.  
Не логировать: опечатки пользователя, чужие старые баги, окружение вне кода.

| Date | Area | Mistake | Solution | Tags |
|------|------|---------|----------|------|
| ISO date | file/module | symptom + cause | one-sentence rule | keywords |

```markdown
| 2026-07-28 | AdminHandlers / _send_message | Nested locale lists → `'list' object has no attribute 'format'` | Flatten: `messages=loc_a + loc_b`, not `[loc_a, loc_b]` | locales, format_variables, _send_message |
```

Перед `_send_message`: locale = `list[str]`; flatten `a + b`; `format_variables` dict применяется к **каждой** строке списка.

Не плодить отдельные файлы на ошибку. Solution — одно предложение.
