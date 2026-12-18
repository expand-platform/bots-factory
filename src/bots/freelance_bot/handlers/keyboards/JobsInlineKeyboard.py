from dataclasses import dataclass

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot_engine.handlers.keyboards.InlineKeyboardView import InlineKeyboardView
from bots.freelance_bot.config.BotButtons import (
    JOB_CANCEL_PREFIX,
    JOB_ENABLE_CALLBACK,
    JOB_INFO_PREFIX,
)
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES


@dataclass(frozen=True)
class JobRow:
    job_id: str
    text: str
    label: str
    cancellable: bool = True


@dataclass
class JobsInlineKeyboard:
    messages: dict[str, list[str]]

    def render(
        self,
        rows: tuple[JobRow, ...],
        *,
        show_enable_scan: bool = False,
    ) -> InlineKeyboardView:
        title = self.messages[SETTINGS_MESSAGES.jobs_title][0]
        keyboard = InlineKeyboardMarkup(row_width=2)

        if not rows:
            keyboard.add(
                InlineKeyboardButton(
                    text=self.messages[SETTINGS_MESSAGES.jobs_enable_button][0],
                    callback_data=JOB_ENABLE_CALLBACK,
                )
            )
            return InlineKeyboardView(
                text=f"{title}\n\n{self.messages[SETTINGS_MESSAGES.jobs_empty][0]}",
                inline_keyboard=keyboard,
            )

        stop_label = self.messages[SETTINGS_MESSAGES.jobs_cancel_button][0]
        for row in rows:
            buttons = [
                InlineKeyboardButton(
                    text=row.label,
                    callback_data=f"{JOB_INFO_PREFIX}-{row.job_id}",
                )
            ]
            if row.cancellable:
                buttons.append(
                    InlineKeyboardButton(
                        text=stop_label,
                        callback_data=f"{JOB_CANCEL_PREFIX}-{row.job_id}",
                    )
                )
            keyboard.add(*buttons)
        if show_enable_scan:
            keyboard.add(
                InlineKeyboardButton(
                    text=self.messages[SETTINGS_MESSAGES.jobs_enable_button][0],
                    callback_data=JOB_ENABLE_CALLBACK,
                )
            )
        return InlineKeyboardView(
            text=title,
            inline_keyboard=keyboard,
        )

    def parse_cancel_job_id(self, callback_data: str) -> str | None:
        return self._parse_prefixed(callback_data, JOB_CANCEL_PREFIX)

    def parse_info_job_id(self, callback_data: str) -> str | None:
        return self._parse_prefixed(callback_data, JOB_INFO_PREFIX)

    @staticmethod
    def _parse_prefixed(callback_data: str, prefix: str) -> str | None:
        full_prefix = f"{prefix}-"
        if not callback_data.startswith(full_prefix):
            return None
        job_id = callback_data.removeprefix(full_prefix).strip()
        return job_id or None
