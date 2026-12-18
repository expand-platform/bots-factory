from dataclasses import dataclass

from bot_engine.handlers.keyboards.NumberedListInlineKeyboard import (
    NumberedListInlineKeyboard,
)
from bots.freelance_bot.config.BotButtons import (
    TITLE_ADD_CALLBACK,
    TITLE_DELETE_CALLBACK,
)
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES


@dataclass
class TitleFilterInlineKeyboard(NumberedListInlineKeyboard):
    @classmethod
    def from_messages(cls, messages: dict) -> "TitleFilterInlineKeyboard":
        return cls(
            title=messages[SETTINGS_MESSAGES.keywords_title][0],
            empty_text=messages[SETTINGS_MESSAGES.keywords_empty][0],
            add_label=messages[SETTINGS_MESSAGES.keyword_add_button][0],
            delete_label=messages[SETTINGS_MESSAGES.keyword_delete_button][0],
            add_callback=TITLE_ADD_CALLBACK,
            delete_callback=TITLE_DELETE_CALLBACK,
        )
