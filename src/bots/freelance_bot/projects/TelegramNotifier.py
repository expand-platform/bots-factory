from dataclasses import dataclass
from typing import Any

from bot_engine.api.ApiClients import ApiBlockedError, ApiRateLimitError
from bot_engine.bot.Bot import BaseBot
from bot_engine.languages.Languages import Languages
from bots.freelance_bot.config.BotMessages import POLL_MESSAGES, TODAY_MESSAGES
from bots.freelance_bot.config.Settings import TODAY_REPORT
from bots.freelance_bot.models.ProjectCard import ProjectCard
from bots.freelance_bot.projects.ProjectFormatter import ProjectFormatter
from bots.freelance_bot.projects.TodayReport import TodayReport

_UNSET = object()


@dataclass
class TelegramNotifier:
    """Telegram notifications for FreelanceHunt poll results."""

    bot: BaseBot
    languages: Languages

    def resolve_chat_id(self, *, manual: bool, chat_id: int | None) -> int:
        if manual and chat_id is not None:
            return chat_id
        return self.bot.bot_config.super_admin_id

    def notify_api_error(self, chat_id: int, error: Exception) -> None:
        if isinstance(error, (ApiBlockedError, ApiRateLimitError)):
            print(f"🔴 FreelanceHunt API blocked: {error}")
            self.notify_blocked(chat_id, str(error))
            return
        print(f"🔴 FreelanceHunt API error: {error}")
        self.notify_error(chat_id, str(error))

    def notify_blocked(self, chat_id: int, error: str | None = None) -> None:
        self._send(
            chat_id,
            POLL_MESSAGES.blocked,
            format_variables={"error": error or "unknown error"},
            parse_mode=None,
        )

    def notify_error(self, chat_id: int, error: str) -> None:
        self._send(
            chat_id,
            POLL_MESSAGES.error,
            format_variables={"error": error},
            parse_mode=None,
        )

    def notify_about_project(self, chat_id: int, project: ProjectCard) -> None:
        formatter = ProjectFormatter.from_messages(self.languages.get_messages())
        self._send(
            chat_id,
            POLL_MESSAGES.project,
            format_variables={
                "title": formatter.escape_markdown(project.title),
                "category": formatter.escape_markdown(
                    formatter.format_categories(project.categories)
                ),
                "budget": formatter.escape_markdown(
                    formatter.format_budget(project.budget)
                ),
                "bids": formatter.format_bids(project.bid_count),
                "excerpt": formatter.escape_markdown(project.excerpt),
                "url": project.url,
                "published_at": formatter.escape_markdown(
                    formatter.format_published_at(project.published_at)
                ),
            },
        )

    def notify_no_new_projects(self, chat_id: int) -> None:
        self._send(chat_id, POLL_MESSAGES.no_new_projects)

    def notify_today_report(self, chat_id: int, report: TodayReport) -> None:
        formatter = ProjectFormatter.from_messages(self.languages.get_messages())
        messages = self.languages.get_messages()
        self._send(
            chat_id,
            TODAY_MESSAGES.summary,
            format_variables={"count": report.profile_count},
        )
        if report.low_bid:
            self._send(
                chat_id,
                TODAY_MESSAGES.low_bids,
                format_variables={
                    "max_bids": TODAY_REPORT.max_bid_count,
                    "items": formatter.join_digest_items(
                        report.low_bid,
                        messages[TODAY_MESSAGES.item][0],
                    ),
                },
            )
        else:
            self._send(chat_id, TODAY_MESSAGES.low_bids_empty)
        if report.high_budget:
            self._send(
                chat_id,
                TODAY_MESSAGES.high_budget,
                format_variables={
                    "min_budget": TODAY_REPORT.min_budget_amount,
                    "items": formatter.join_digest_items(
                        report.high_budget,
                        messages[TODAY_MESSAGES.item_with_budget][0],
                    ),
                },
            )
        else:
            self._send(chat_id, TODAY_MESSAGES.high_budget_empty)
        self._send_today_profile(chat_id, report.profile, formatter, messages)

    def _send_today_profile(
        self,
        chat_id: int,
        projects: tuple[ProjectCard, ...],
        formatter: ProjectFormatter,
        messages: dict,
    ) -> None:
        if not projects:
            self._send(chat_id, TODAY_MESSAGES.profile_empty)
            return

        header = messages[TODAY_MESSAGES.profile][0]
        items = formatter.digest_items(
            projects,
            messages[TODAY_MESSAGES.profile_item][0],
            numbered=True,
        )
        packed = "\n\n".join(items)
        if len(header.format(items=packed)) <= TODAY_REPORT.message_limit:
            self._send(
                chat_id,
                TODAY_MESSAGES.profile,
                format_variables={"items": packed},
            )
            return

        chunk = max(TODAY_REPORT.profile_chunk, 1)
        for start in range(0, len(items), chunk):
            block = "\n\n".join(items[start : start + chunk])
            key = TODAY_MESSAGES.profile if start == 0 else TODAY_MESSAGES.profile_more
            self._send(chat_id, key, format_variables={"items": block})

    def _send(
        self,
        chat_id: int,
        message_key: str,
        *,
        format_variables: dict | None = None,
        link_preview_disabled: bool = True,
        parse_mode: Any = _UNSET,
    ) -> None:
        messages = self.languages.get_messages()
        text = messages[message_key]
        payload = text if isinstance(text, list) else [text]
        kwargs: dict[str, Any] = {
            "chat_id": chat_id,
            "messages": payload,
            "format_variables": format_variables,
            "link_preview_disabled": link_preview_disabled,
        }
        if parse_mode is not _UNSET:
            kwargs["parse_mode"] = parse_mode
        self.bot._send_message(**kwargs)
