from dataclasses import dataclass
from typing import Any, Optional

from telebot.types import Message

from bot_engine.handlers.keyboards.ReplyKeyboardMenu import ReplyKeyboardMenu
from bots.freelance_bot.config.BotButtons import (
    AUTO_SCAN_DISABLED_LABEL,
    AUTO_SCAN_ENABLED_LABEL,
    BOT_BUTTONS,
)
from bots.freelance_bot.config.BotMessages import POLL_MESSAGES
from bots.freelance_bot.database.SettingsRepository import SettingsRepository


@dataclass
class SettingsReplyKeyboard(ReplyKeyboardMenu):
    """Reply menus: main → settings. One Back button per level."""

    settings_repo: SettingsRepository

    def show_main_menu(
        self,
        chat_id: int,
        *,
        user_id: int | None = None,
        format_variables: Optional[Any] = None,
    ) -> None:
        self.send_menu(
            chat_id,
            POLL_MESSAGES.main_menu,
            [BOT_BUTTONS.main_menu, BOT_BUTTONS.settings],
            user_id=user_id,
            row_width=1,
            format_variables=format_variables,
            clear_state=True,
        )

    def show_settings_menu(
        self,
        chat_id: int,
        *,
        user_id: int | None = None,
        message_key: str = POLL_MESSAGES.settings_menu,
    ) -> None:
        self.send_menu(
            chat_id,
            message_key,
            [
                BOT_BUTTONS.auto_scan,
                BOT_BUTTONS.categories,
                BOT_BUTTONS.keywords,
                BOT_BUTTONS.project_filters,
                BOT_BUTTONS.jobs,
                BOT_BUTTONS.work_hours,
                BOT_BUTTONS.poll_interval,
                BOT_BUTTONS.back,
            ],
            user_id=user_id,
            row_width=1,
            clear_state=True,
            label_indexes=self._auto_scan_label_indexes(),
        )

    def _auto_scan_label_indexes(self) -> dict[str, int]:
        enabled = self.settings_repo.get().scan_enabled
        return {
            BOT_BUTTONS.auto_scan: (
                AUTO_SCAN_ENABLED_LABEL if enabled else AUTO_SCAN_DISABLED_LABEL
            )
        }

    def go_back(self, message: Message) -> None:
        self.show_main_menu(message.chat.id, user_id=message.from_user.id)
