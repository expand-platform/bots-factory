from dataclasses import dataclass
from datetime import datetime, timedelta

from bot_engine.utils.DateTimeZones import DateTimeZones
from bots.freelance_bot.config.BotMessages import POLL_MESSAGES
from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class ProjectFormatter:
    """Human-readable project fields for Telegram cards (Europe/Kyiv)."""

    today_template: str = "Сегодня, {time}"
    yesterday_template: str = "Вчера, {time}"
    older_template: str = "{date}, {time}"
    budget_missing: str = "Бюджет не указан"
    empty_categories: str = "—"
    bids_template: str = "Откликнулось: *{count}*"

    @classmethod
    def from_messages(cls, messages: dict) -> "ProjectFormatter":
        return cls(
            today_template=messages[POLL_MESSAGES.published_today][0],
            yesterday_template=messages[POLL_MESSAGES.published_yesterday][0],
            older_template=messages[POLL_MESSAGES.published_older][0],
            budget_missing=messages[POLL_MESSAGES.budget_missing][0],
            bids_template=messages[POLL_MESSAGES.bids][0],
        )

    def format_published_at(
        self,
        raw: str,
        *,
        now: datetime | None = None,
    ) -> str:
        parsed = DateTimeZones.parse_iso(raw)
        if parsed is None:
            return raw.strip()

        local = DateTimeZones.to_local(parsed)
        current = DateTimeZones.to_local(now) if now else DateTimeZones.now()
        time_text = local.strftime("%H:%M")
        local_date = local.date()
        today = current.date()

        if local_date == today:
            return self.today_template.format(time=time_text)
        if local_date == today - timedelta(days=1):
            return self.yesterday_template.format(time=time_text)
        return self.older_template.format(
            date=local.strftime("%d.%m.%Y"),
            time=time_text,
        )

    def format_budget(self, budget: str) -> str:
        value = budget.strip()
        return value if value else self.budget_missing

    def format_categories(self, categories: tuple[str, ...]) -> str:
        if not categories:
            return self.empty_categories
        return ", ".join(categories)

    def format_bids(self, bid_count: int) -> str:
        return self.bids_template.format(count=bid_count)

    @staticmethod
    def escape_markdown(text: str) -> str:
        escaped = text
        for char in ("\\", "_", "*", "`", "["):
            escaped = escaped.replace(char, f"\\{char}")
        return escaped

    def format_digest_item(
        self,
        project: ProjectCard,
        template: str,
        *,
        index: int | None = None,
    ) -> str:
        return template.format(
            index=index or 0,
            title=self.escape_markdown(project.title),
            budget=self.escape_markdown(self.format_budget(project.budget)),
            bids=self.format_bids(project.bid_count),
            url=project.url,
        )

    def digest_items(
        self,
        projects: tuple[ProjectCard, ...],
        template: str,
        *,
        numbered: bool = False,
    ) -> list[str]:
        blocks: list[str] = []
        for offset, project in enumerate(projects, start=1):
            blocks.append(
                self.format_digest_item(
                    project,
                    template,
                    index=offset if numbered else None,
                )
            )
        return blocks

    def join_digest_items(
        self,
        projects: tuple[ProjectCard, ...],
        template: str,
        *,
        numbered: bool = False,
    ) -> str:
        return "\n\n".join(
            self.digest_items(projects, template, numbered=numbered)
        )
