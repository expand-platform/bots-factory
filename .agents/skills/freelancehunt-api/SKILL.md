---
name: freelancehunt-api
description: FreelanceHunt API 2.0 contract, endpoints, models, and saved JSON samples. Use when changing FreelanceHuntApi, ProjectResource, SkillResource, CategoryFilter, scanner pagination, or project/skills response shapes — read samples instead of re-fetching the API.
---

# FreelanceHunt API 2.0

Docs: [https://apidocs.freelancehunt.com/#861d2281-e823-46bb-8b94-5d587ea2f404](https://apidocs.freelancehunt.com/#861d2281-e823-46bb-8b94-5d587ea2f404)

**Do not re-fetch live JSON** to inspect shapes. Read samples in this folder first. Hit the API only to refresh samples after a confirmed contract change.

## Client

- Engine: `bot_engine.api.ApiClients.BaseApiClient` — Bearer token, 429 `Retry-After`
- Bot: `bots.freelance_bot.api.FreelanceHuntApi`
- Token: `.env` `FH_API_TOKEN`
- Base: `https://api.freelancehunt.com/v2`
- Header: `Authorization: Bearer {token}`
- Language: `Accept-Language: uk` (also `ru`, `en`)
- Pagination: `?page[number]=2` (brackets required)

## Endpoints we use

| Method | Path | Sample | Model / client |
|--------|------|--------|----------------|
| GET | `/projects` | [samples/projects-list.json](samples/projects-list.json) | `ProjectsList` / `list_projects(page=)` |
| GET | `/projects/{id}` | [samples/project-details.json](samples/project-details.json) | `ProjectDetails` / `get_project(id)` |
| GET | `/skills` | [samples/skills.json](samples/skills.json) | `SkillsList` / `list_skills()` |

`data` on the list is an **array**; on details it is **one object**. The project resource itself is the same shape.

Skills: `attributes.group.id` + `attributes.group.name`. Full catalog: [samples/skill-groups.md](samples/skill-groups.md). Persisted in Mongo `skills` (`id`, `name`, `category_id`, `category_name`, `is_watched`, `is_selected`). First sync seeds watch flags from [`WatchedCategory.py`](../../../src/bots/freelance_bot/filters/WatchedCategory.py). Grouped fetch: `list_skill_groups()`.

## Nulls and extras

- `budget`, `location`, `freelancer`, `is_personal` may be `null`
- Live list may also include `tags` and extra employer fields (`rating`, reviews) — keep them optional on models
- Status `id: 11` = open for proposals

## Refresh samples

```bash
PYTHONPATH=src poetry run python -c "
from pathlib import Path
import json
from bots.freelance_bot.config.BotConfig import BOT_CONFIG
from bots.freelance_bot.api.FreelanceHuntApi import FreelanceHuntApi
api = FreelanceHuntApi(token=BOT_CONFIG.fh_api_token)
root = Path('.agents/skills/freelancehunt-api/samples')
# then write api.get(...) JSON — never commit the token
"
```

Overwrite files in `samples/`. Keep project samples to **1 item**. Keep full `skills.json`.
