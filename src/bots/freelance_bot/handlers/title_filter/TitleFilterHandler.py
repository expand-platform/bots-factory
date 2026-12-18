from dataclasses import dataclass

from bot_engine.handlers.NumberedListCrudHandler import (
    NumberedListCrudHandler,
    NumberedListCrudKeys,
)
from bot_engine.handlers.validators.CommaListValidator import CommaListValidator
from bots.freelance_bot.bot.states.TitleFilterStates import TitleFilterStates
from bots.freelance_bot.config.BotButtons import (
    BOT_BUTTONS,
    TITLE_ADD_CALLBACK,
    TITLE_DELETE_CALLBACK,
)
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.handlers.keyboards.TitleFilterInlineKeyboard import (
    TitleFilterInlineKeyboard,
)


@dataclass
class TitleFilterHandler(NumberedListCrudHandler):
    settings_repo: SettingsRepository

    def __post_init__(self) -> None:
        self.validator = CommaListValidator()
        self.inline_keyboard = TitleFilterInlineKeyboard.from_messages(self.messages)
        self.reply_button_key = BOT_BUTTONS.keywords
        self.add_callback = TITLE_ADD_CALLBACK
        self.delete_callback = TITLE_DELETE_CALLBACK
        self.add_state = TitleFilterStates.title_add
        self.delete_state = TitleFilterStates.title_delete
        self.keys = NumberedListCrudKeys(
            add_prompt=SETTINGS_MESSAGES.keyword_add_prompt,
            delete_prompt=SETTINGS_MESSAGES.keyword_delete_prompt,
            invalid=SETTINGS_MESSAGES.keyword_invalid,
            duplicate=SETTINGS_MESSAGES.keyword_duplicate,
            limit=SETTINGS_MESSAGES.keyword_limit,
            delete_invalid=SETTINGS_MESSAGES.keyword_delete_invalid,
            delete_empty=SETTINGS_MESSAGES.keyword_delete_empty,
            limit_format_key="max_keywords",
        )

    def get_items(self) -> tuple[str, ...]:
        return self.settings_repo.get().keywords

    def persist_added(self, names: tuple[str, ...]) -> None:
        self.settings_repo.add_keywords(names)

    def persist_removed(self, indexes: tuple[int, ...]) -> None:
        self.settings_repo.remove_keywords_at(indexes)
