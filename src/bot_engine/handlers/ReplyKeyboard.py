from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Optional, Union

from telebot import TeleBot
from telebot.types import KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove

from bot_engine.bot.Bot import BaseBot
from bot_engine.data.Users import ACCESS_LEVEL
from bot_engine.database.Database import BaseDatabase
from bot_engine.handlers.HandlerHelpers import HandlerHelpers
from bot_engine.languages.Languages import Languages


@dataclass
class ReplyKeyboardHandlers:
    """
    Reply-keyboard helpers with locale-aware button labels.

    Register handlers via button_key (locale-agnostic id from bot config).
    Incoming text is matched against labels from all registered locales.
    """

    database: BaseDatabase
    languages: Languages
    bot: BaseBot
    helpers: HandlerHelpers

    _bot: TeleBot = field(init=False)

    def __post_init__(self) -> None:
        self._bot = self.bot._bot
        self._Helpers = self.helpers

    def create_reply_keyboard(
        self,
        button_keys: list[str],
        *,
        row_width: int = 2,
        resize_keyboard: bool = True,
        one_time_keyboard: bool = False,
        user_language: Optional[str] = None,
        label_indexes: Optional[dict[str, int]] = None,
    ) -> ReplyKeyboardMarkup:
        keyboard = ReplyKeyboardMarkup(
            resize_keyboard=resize_keyboard,
            one_time_keyboard=one_time_keyboard,
            row_width=row_width,
        )
        buttons = [
            KeyboardButton(text=label)
            for key in button_keys
            if (
                label := self._visible_label(
                    key,
                    user_language=user_language,
                    label_indexes=label_indexes,
                )
            )
        ]
        if buttons:
            keyboard.add(*buttons)
        return keyboard

    def _visible_label(
        self,
        button_key: str,
        *,
        user_language: Optional[str] = None,
        label_indexes: Optional[dict[str, int]] = None,
    ) -> str | None:
        """One on-screen label; locale list = match aliases (see on_reply_button)."""
        labels = self.languages.get_button_labels(
            button_key, user_language=user_language
        )
        if not labels:
            return None
        index = 0
        if label_indexes and button_key in label_indexes:
            chosen = label_indexes[button_key]
            if 0 <= chosen < len(labels):
                index = chosen
        return labels[index]

    def send_reply_keyboard(
        self,
        *,
        chat_id: int,
        messages: str | list[str],
        button_keys: list[str],
        row_width: int = 2,
        user_language: Optional[str] = None,
        format_variables: Optional[Union[str, int, list, dict]] = None,
        link_preview_disabled: bool = False,
        label_indexes: Optional[dict[str, int]] = None,
    ) -> None:
        keyboard = self.create_reply_keyboard(
            button_keys,
            row_width=row_width,
            user_language=user_language,
            label_indexes=label_indexes,
        )
        self.bot._send_message(
            chat_id=chat_id,
            messages=messages,
            format_variables=format_variables,
            reply_markup=keyboard,
            link_preview_disabled=link_preview_disabled,
        )

    def remove_reply_keyboard(
        self,
        *,
        chat_id: int,
        messages: str | list[str] | None = None,
    ) -> None:
        markup = ReplyKeyboardRemove()
        if messages:
            self.bot._send_message(chat_id=chat_id, messages=messages, reply_markup=markup)
        else:
            self._bot.send_message(chat_id, " ", reply_markup=markup)

    def on_reply_button(
        self,
        *,
        button_key: str,
        handler: Callable[[Message], None],
        access_level: list[str] | None = None,
        action_name: Optional[str] = None,
    ) -> None:
        if access_level is None:
            access_level = [
                ACCESS_LEVEL.USER,
                ACCESS_LEVEL.ADMIN,
                ACCESS_LEVEL.SUPER_ADMIN,
            ]

        labels = self.languages.get_all_button_labels(button_key)

        @self._bot.message_handler(
            func=lambda message: message.content_type == "text" and message.text in labels,
            access_level=access_level,
        )
        def reply_button_handler(message: Message) -> None:
            handler(message)
            self._Helpers.record_action(message, action_name or button_key)
