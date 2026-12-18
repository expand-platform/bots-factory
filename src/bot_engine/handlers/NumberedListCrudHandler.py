from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from telebot.types import CallbackQuery, Message

from bot_engine.handlers.FeatureHandler import FeatureHandler
from bot_engine.handlers.ReplyKeyboard import ReplyKeyboardHandlers
from bot_engine.handlers.keyboards.NumberedListInlineKeyboard import (
    NumberedListInlineKeyboard,
)
from bot_engine.handlers.validators.CommaListValidator import CommaListValidator


@dataclass(frozen=True)
class NumberedListCrudKeys:
    """Locale keys for numbered-list CRUD prompts and errors."""

    add_prompt: str
    delete_prompt: str
    invalid: str
    duplicate: str
    limit: str
    delete_invalid: str
    delete_empty: str
    limit_format_key: str = "max_items"


@dataclass
class NumberedListCrudHandler(FeatureHandler):
    """Numbered list + inline Add/Delete; comma-separated names and 1-based indexes."""

    inline_keyboard: NumberedListInlineKeyboard = field(init=False)
    validator: CommaListValidator = field(init=False)
    reply_button_key: str = field(init=False)
    add_callback: str = field(init=False)
    delete_callback: str = field(init=False)
    add_state: Any = field(init=False)
    delete_state: Any = field(init=False)
    keys: NumberedListCrudKeys = field(init=False)

    def get_items(self) -> tuple[str, ...]:
        raise NotImplementedError

    def persist_added(self, names: tuple[str, ...]) -> None:
        raise NotImplementedError

    def persist_removed(self, indexes: tuple[int, ...]) -> None:
        raise NotImplementedError

    def set_handlers(
        self,
        *,
        reply: ReplyKeyboardHandlers,
        access_level: list,
        is_free_text: Callable[[Message], bool],
    ) -> None:
        @self.telebot.callback_query_handler(
            func=lambda call: call.data == self.add_callback,
            access_level=access_level,
        )
        def add_callback(call: CallbackQuery) -> None:
            self.prompt_add(call)

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == self.delete_callback,
            access_level=access_level,
        )
        def delete_callback(call: CallbackQuery) -> None:
            self.prompt_delete(call)

        reply.on_reply_button(
            button_key=self.reply_button_key,
            handler=lambda message: self.show_menu(
                message.chat.id, user_id=message.from_user.id
            ),
            access_level=access_level,
            action_name=self.reply_button_key,
        )

        @self.telebot.message_handler(
            state=self.add_state,
            content_types=["text"],
            access_level=access_level,
            func=is_free_text,
        )
        def save_items(message: Message, state) -> None:
            self.save_from_message(message, state)

        @self.telebot.message_handler(
            state=self.delete_state,
            content_types=["text"],
            access_level=access_level,
            func=is_free_text,
        )
        def delete_items(message: Message, state) -> None:
            self.delete_from_message(message, state)

    def show_menu(self, chat_id: int, *, user_id: int | None = None) -> None:
        if user_id is not None:
            self.telebot.delete_state(user_id, chat_id)

        view = self.inline_keyboard.render(self.get_items())
        self.bot._send_message(
            chat_id=chat_id,
            messages=view.text,
            reply_markup=view.inline_keyboard,
            parse_mode=None,
        )

    def prompt_add(self, call: CallbackQuery) -> None:
        self.telebot.answer_callback_query(call.id, "")
        self._enter(
            call.from_user.id,
            call.message.chat.id,
            self.add_state,
        )
        self.bot._send_message(
            chat_id=call.message.chat.id,
            messages=self.messages[self.keys.add_prompt],
        )

    def prompt_delete(self, call: CallbackQuery) -> None:
        items = self.get_items()
        if not items:
            self.telebot.answer_callback_query(
                call.id,
                self.messages[self.keys.delete_empty][0],
                show_alert=True,
            )
            return

        self.telebot.answer_callback_query(call.id, "")
        self._enter(
            call.from_user.id,
            call.message.chat.id,
            self.delete_state,
        )
        self.bot._send_message(
            chat_id=call.message.chat.id,
            messages=self.messages[self.keys.delete_prompt],
        )

    def save_from_message(self, message: Message, state=None) -> None:
        items = self.get_items()
        names = self.validator.parse_names(message.text or "")
        if names is None:
            self._retry(message, self.keys.invalid)
            return

        existing = {item.lower() for item in items}
        new_names = tuple(name for name in names if name.lower() not in existing)
        if not new_names:
            self._retry(message, self.keys.duplicate)
            return

        if len(items) + len(new_names) > self.validator.max_items:
            self._retry(
                message,
                self.keys.limit,
                format_variables={
                    self.keys.limit_format_key: self.validator.max_items
                },
            )
            return

        self.persist_added(new_names)
        self._leave(message, state)
        self.show_menu(message.chat.id)

    def delete_from_message(self, message: Message, state=None) -> None:
        items = self.get_items()
        indexes = self.validator.parse_indexes(message.text or "", len(items))
        if indexes is None:
            self._retry(message, self.keys.delete_invalid)
            return

        self.persist_removed(indexes)
        self._leave(message, state)
        self.show_menu(message.chat.id)
