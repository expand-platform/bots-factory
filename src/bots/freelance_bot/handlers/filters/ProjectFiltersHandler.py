from collections.abc import Callable
from dataclasses import dataclass, field

from telebot.types import CallbackQuery, Message

from bot_engine.handlers.FeatureHandler import FeatureHandler
from bot_engine.handlers.ReplyKeyboard import ReplyKeyboardHandlers
from bots.freelance_bot.bot.states.SettingsStates import SettingsStates
from bots.freelance_bot.config.BotButtons import (
    BOT_BUTTONS,
    FILTER_BIDS_CALLBACK,
    FILTER_PERSONAL_CALLBACK,
    FILTER_PREMIUM_CALLBACK,
    FILTER_REMOTE_CALLBACK,
)
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.handlers.keyboards.ProjectFiltersInlineKeyboard import (
    ProjectFiltersInlineKeyboard,
)
from bots.freelance_bot.handlers.validators.SettingsValidator import SettingsValidator


@dataclass
class ProjectFiltersHandler(FeatureHandler):
    settings_repo: SettingsRepository
    validator: SettingsValidator = field(default_factory=SettingsValidator)
    inline_keyboard: ProjectFiltersInlineKeyboard = field(init=False)

    def __post_init__(self) -> None:
        self.inline_keyboard = ProjectFiltersInlineKeyboard(messages=self.messages)

    def set_handlers(
        self,
        *,
        reply: ReplyKeyboardHandlers,
        access_level: list,
        is_free_text: Callable[[Message], bool],
    ) -> None:
        reply.on_reply_button(
            button_key=BOT_BUTTONS.project_filters,
            handler=lambda message: self.show_menu(
                message.chat.id, user_id=message.from_user.id
            ),
            access_level=access_level,
            action_name=BOT_BUTTONS.project_filters,
        )

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == FILTER_BIDS_CALLBACK,
            access_level=access_level,
        )
        def prompt_max_bid(call: CallbackQuery) -> None:
            self.prompt_max_bid(call)

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == FILTER_REMOTE_CALLBACK,
            access_level=access_level,
        )
        def toggle_remote(call: CallbackQuery) -> None:
            self.settings_repo.toggle_is_remote_job()
            self._refresh(call)

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == FILTER_PREMIUM_CALLBACK,
            access_level=access_level,
        )
        def toggle_premium(call: CallbackQuery) -> None:
            self.settings_repo.toggle_skip_premium()
            self._refresh(call)

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == FILTER_PERSONAL_CALLBACK,
            access_level=access_level,
        )
        def toggle_personal(call: CallbackQuery) -> None:
            self.settings_repo.toggle_skip_personal()
            self._refresh(call)

        @self.telebot.message_handler(
            state=SettingsStates.max_bid_count,
            content_types=["text"],
            access_level=access_level,
            func=is_free_text,
        )
        def save_max_bid_count(message: Message, state) -> None:
            self.save_max_bid_count(message, state)

    def show_menu(self, chat_id: int, *, user_id: int | None = None) -> None:
        if user_id is not None:
            self.telebot.delete_state(user_id, chat_id)
        view = self.inline_keyboard.render(self.settings_repo.get())
        self.bot._send_message(
            chat_id=chat_id,
            messages=view.text,
            reply_markup=view.inline_keyboard,
            parse_mode=None,
        )

    def prompt_max_bid(self, call: CallbackQuery) -> None:
        self.telebot.answer_callback_query(call.id, "")
        settings = self.settings_repo.get()
        self._enter(call.from_user.id, call.message.chat.id, SettingsStates.max_bid_count)
        self.bot._send_message(
            chat_id=call.message.chat.id,
            messages=self.messages[SETTINGS_MESSAGES.max_bid_prompt],
            format_variables={"max_bid_count": settings.max_bid_count},
        )

    def save_max_bid_count(self, message: Message, state=None) -> None:
        max_bid_count = self.validator.parse_max_bid_count(message.text or "")
        if max_bid_count is None:
            self._retry(message, SETTINGS_MESSAGES.invalid_max_bid)
            return

        self.settings_repo.save_max_bid_count(max_bid_count)
        self._leave(message, state)
        self.show_menu(message.chat.id, user_id=message.from_user.id)

    def _refresh(self, call: CallbackQuery) -> None:
        self.telebot.answer_callback_query(call.id, "")
        view = self.inline_keyboard.render(self.settings_repo.get())
        try:
            self.telebot.edit_message_text(
                view.text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=view.inline_keyboard,
            )
        except Exception:
            self.show_menu(call.message.chat.id)
