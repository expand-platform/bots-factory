from dataclasses import dataclass

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot_engine.handlers.keyboards.InlineKeyboardView import InlineKeyboardView
from bots.freelance_bot.config.BotButtons import (
    FILTER_BIDS_CALLBACK,
    FILTER_PERSONAL_CALLBACK,
    FILTER_PREMIUM_CALLBACK,
    FILTER_REMOTE_CALLBACK,
)
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES
from bots.freelance_bot.config.Settings import BotSettings


@dataclass
class ProjectFiltersInlineKeyboard:
    messages: dict[str, list[str]]

    def render(self, settings: BotSettings) -> InlineKeyboardView:
        on = self.messages[SETTINGS_MESSAGES.filter_on][0]
        off = self.messages[SETTINGS_MESSAGES.filter_off][0]
        title = self.messages[SETTINGS_MESSAGES.filters_title][0]
        only_projects = not settings.is_remote_job
        body = self.messages[SETTINGS_MESSAGES.filters_body][0].format(
            max_bid_count=settings.max_bid_count,
            is_remote_job=on if only_projects else off,
            skip_premium=on if settings.skip_premium else off,
            skip_personal=on if settings.skip_personal else off,
        )
        keyboard = InlineKeyboardMarkup(row_width=1)
        keyboard.add(
            InlineKeyboardButton(
                text=self.messages[SETTINGS_MESSAGES.filter_bids_button][0].format(
                    max_bid_count=settings.max_bid_count
                ),
                callback_data=FILTER_BIDS_CALLBACK,
            ),
            InlineKeyboardButton(
                text=self.messages[SETTINGS_MESSAGES.filter_remote_button][0].format(
                    state=on if only_projects else off
                ),
                callback_data=FILTER_REMOTE_CALLBACK,
            ),
            InlineKeyboardButton(
                text=self.messages[SETTINGS_MESSAGES.filter_premium_button][0].format(
                    state=on if settings.skip_premium else off
                ),
                callback_data=FILTER_PREMIUM_CALLBACK,
            ),
            InlineKeyboardButton(
                text=self.messages[SETTINGS_MESSAGES.filter_personal_button][0].format(
                    state=on if settings.skip_personal else off
                ),
                callback_data=FILTER_PERSONAL_CALLBACK,
            ),
        )
        return InlineKeyboardView(
            text=f"{title}\n\n{body}",
            inline_keyboard=keyboard,
        )
